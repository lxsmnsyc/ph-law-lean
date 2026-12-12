// macOS only: writes the text layer of a PDF with PDFKit, pages separated by a form feed.
// Used once for data/nirc/sources/consolidated/aac-nirc-2026.pdf.
// Build and run: swiftc -O -o pdftxt tools/pdftxt.swift && ./pdftxt in.pdf out.txt
import Foundation
import PDFKit

let args = CommandLine.arguments
guard let doc = PDFDocument(url: URL(fileURLWithPath: args[1])) else { exit(1) }
var out = ""
for i in 0..<doc.pageCount {
    if let p = doc.page(at: i), let s = p.string { out += s; out += "\n\u{0C}\n" }
}
try out.write(toFile: args[2], atomically: true, encoding: .utf8)
print("pages", doc.pageCount)
