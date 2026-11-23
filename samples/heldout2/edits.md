# Edits v1 -> v2 (Operating Systems, lecture 4)

1. Title slide: lecture date changed from 12 March 2026 to 19 March 2026 (main text).
2. "What an operating system does": rewritten in other words, same points, same slide.
3. New slide "Zombie and orphan processes" inserted after the fork() slide.
4. Slide "Threads versus processes" dropped.
5. Scheduling goals list (revealed step by step): a fifth step, "Low overhead", added as a new page.
6. Typo fixed on the metrics slide: "Wating time" -> "Waiting time".
7. "Shortest job first" slide replaced by a different slide, "Priority scheduling" (one removed, one inserted).
8. Running header section name for the scheduling pages changed from "Scheduling" to "CPU scheduling" (header only; the text of those pages is unchanged).
9. Page-table translation example: number corrected (address 8200 maps to page 2 offset 8, the old slide said offset 80, and the physical result changes).
10. Page-table figure redrawn: same labels, new colours, the used entry highlighted and a dashed frame added.
11. Slide "Thrashing" moved up, to just after the effective access time slide (same section).
12. Appendix slide on Belady's anomaly dropped.

Page numbers in the footer shift after inserts/removals; those pages differ only in the margin.

Correction made after running slidediff (the only change to this folder): edit 11 did
not happen. In v1.pdf "Thrashing" (page 29) already comes right after "Effective
access time" (page 28), and in v2.pdf the two are pages 29 and 30 in the same order,
so no slide moved. expected.json said `moved` for old 29 -> new 30; it now says
`margin` (only the page number changed), which is what the two PDFs contain.
