# Class Schedule Review

A review dashboard for TCC deans and program leads.

- Fill rates, heat maps and year-to-year changes
- High-demand and low-enrollment lists
- **Program check:** can a student follow the 2026-2027 catalog semester by semester?
- **Risks to consider:** missing, full or fragile required courses, and catalog order questions

## Use
1. Open the page.
2. Choose **Load class status files** and select SIS class status exports (VXUSR122, .xlsx). Load the latest Fall and Spring terms to check both halves of each program.
3. Pick a tab.

Files are read in the browser. Nothing is uploaded, and the page is blocked from sending data.

## Update the catalog each year
`python tools/update_catalog.py "<catalog>.docx" 2027-2028` (needs pandoc)

## Do not commit data
Class status exports and "dean copy" files hold instructor and enrollment detail. Never add them to this repository.

Includes SheetJS (Apache-2.0) and Barlow fonts (SIL OFL).
