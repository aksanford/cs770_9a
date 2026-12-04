# Build an ACM sigconf (acmart) PDF of the paper: paper/paper_acm.pdf
#
# paper.qmd stays the single source and renders to Word as usual. This script
# renders a copy of it to LaTeX with the acmart class and compiles the PDF.
#
# Run from the project root (open cs770_9a.Rproj):
#   Rscript paper/build_acm.R
#
# Requires Quarto (on PATH) and TinyTeX (tinytex installs any missing LaTeX packages,
# including acmart, on first run). Render scripts/figures.qmd first so the
# figures are current.

paper_dir <- here::here("paper")
src <- file.path(paper_dir, "paper.qmd")
qmd <- file.path(paper_dir, "paper_acm.qmd")
tex <- file.path(paper_dir, "paper_acm.tex")

# 1. Copy of paper.qmd with an acmart LaTeX format --------------------------

lines <- readLines(src, encoding = "UTF-8")
yaml_end <- which(lines == "---")[2]
fmt_start <- which(lines == "format:")
fmt_start <- fmt_start[fmt_start < yaml_end][1]

acm_format <- c(
  "format:",
  "  latex:",
  "    documentclass: acmart",
  "    classoption: [sigconf, nonacm]",
  "    number-sections: true",
  "    cite-method: natbib",
  "    biblio-style: ACM-Reference-Format"
)
lines <- c(lines[seq_len(fmt_start - 1)], acm_format, lines[yaml_end:length(lines)])

# Figures span both columns
lines <- gsub(
  '(\\.png\\)\\{#fig-[a-z0-9-]+) width="([0-9]+%)"\\}',
  '\\1 fig-env="figure*" width="\\2"}',
  lines
)
writeLines(lines, qmd, useBytes = TRUE)

# 2. Render to LaTeX ----------------------------------------------------------

quarto_bin <- Sys.getenv("QUARTO_PATH", Sys.which("quarto"))
if (!nzchar(quarto_bin)) stop("Quarto not found: add it to PATH or set QUARTO_PATH")
status <- system2(quarto_bin, c("render", shQuote(qmd), "--to", "latex", "--quiet"))
if (status != 0 || !file.exists(tex)) stop("quarto render failed")

# 3. Adapt pandoc's LaTeX to acmart -------------------------------------------

x <- paste(readLines(tex, encoding = "UTF-8"), collapse = "\n")

# longtable does not work in two-column mode: convert each to a float that
# spans both columns.
lt <- paste0(
  "(?s)\\\\begin\\{longtable\\}\\[\\]\\{(.*?)\\}\\s*\\n",
  "\\\\caption\\{(.*?)\\}(\\\\label\\{[^}]*\\})\\\\tabularnewline\\s*\\n",
  "(.*?)\\\\endfirsthead.*?\\\\endlastfoot\\s*\\n(.*?)\\\\end\\{longtable\\}"
)
to_float <- function(m) {
  p <- regmatches(m, regexec(lt, m, perl = TRUE))[[1]]
  env <- "table*"
  paste0(
    "\\begin{", env, "}\n\\caption{", p[3], "}", p[4], "\n",
    "\\begin{tabular}{", p[2], "}\n", p[5], p[6],
    "\\bottomrule\n\\end{tabular}\n\\end{", env, "}"
  )
}
m <- gregexpr(lt, x, perl = TRUE)
regmatches(x, m) <- list(vapply(regmatches(x, m)[[1]], to_float, ""))

# acmart expects the abstract before \maketitle
abs <- regmatches(x, regexpr("(?s)\\\\begin\\{abstract\\}.*?\\\\end\\{abstract\\}", x, perl = TRUE))
if (length(abs)) {
  x <- sub(abs, "", x, fixed = TRUE)
  x <- sub("\\maketitle", paste0(abs, "\n\\maketitle"), x, fixed = TRUE)
}

# Use acmart's paragraph spacing, not pandoc's parskip
x <- sub("\\usepackage{parskip}", "", x, fixed = TRUE)

# acmart loads its own math fonts (amssymb clashes) and forbids redefining
# \paragraph, which pandoc's template does
x <- sub("\\usepackage{amsmath,amssymb}", "\\usepackage{amsmath}", x, fixed = TRUE)
x <- sub(
  "(?s)% Make \\\\paragraph and \\\\subparagraph free-standing\\n\\\\makeatletter.*?\\\\makeatother\\n",
  "", x, perl = TRUE
)

# Bibliography (natbib with the ACM style)
x <- sub(
  "\\protect\\phantomsection\\label{refs}",
  "\\bibliographystyle{ACM-Reference-Format}\n\\bibliography{references}",
  x, fixed = TRUE
)

# Symbols pdflatex does not map by default
uni <- c(
  "2212" = "\\ensuremath{-}", "00B1" = "\\ensuremath{\\pm}",
  "00D7" = "\\ensuremath{\\times}", "2264" = "\\ensuremath{\\leq}",
  "2265" = "\\ensuremath{\\geq}", "03B1" = "\\ensuremath{\\alpha}",
  "03C1" = "\\ensuremath{\\rho}"
)
decl <- paste0("\\DeclareUnicodeCharacter{", names(uni), "}{", uni, "}", collapse = "\n")
x <- sub("\\begin{document}", paste0(decl, "\n\\begin{document}"), x, fixed = TRUE)

writeLines(enc2utf8(x), tex, useBytes = TRUE)

# 4. Compile and clean up -----------------------------------------------------

old <- setwd(paper_dir)
on.exit(setwd(old), add = TRUE)
tinytex::pdflatex("paper_acm.tex", bib_engine = "bibtex")
unlink(c("paper_acm.qmd", "paper_acm.tex", "paper_acm.log"))

cat("Wrote", file.path(paper_dir, "paper_acm.pdf"), "\n")
