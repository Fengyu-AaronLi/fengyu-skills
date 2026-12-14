#!/usr/bin/env python3
"""Generate lecture-week3.md and lecture-week3.pdf for the course-study-compiler evals.

Only the Python 3 standard library is used. Run it from any folder:

    python3 make_fixtures.py

Both files are written next to this script. Pages 5 and 6 of the PDF carry a
single grey image and no text at all, so a reader that extracts text page by
page finds nothing there. In the Markdown version those two pages hold one line
saying the page is a scanned image.

Fictional course. All material is original to this repository, for testing only.
"""

import os
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
SCANNED = "[This page is a scanned image. No text layer.]"
NOTICE_EN = "Fictional course. Original material written for this repository, for testing only."

PAGES = [
    [
        "DEMO1001 Foundations of Finance (fictional course)",
        "Week 3: Time Value of Money",
        "",
        NOTICE_EN,
        "",
        "Learning outcomes for this week. After Week 3 you should be able to:",
        "LO1 Explain why a dollar today is worth more than a dollar next year.",
        "LO2 Compute the future value (FV) and present value (PV) of a single cash flow.",
        "LO3 Convert a stated annual rate (APR) into an effective annual rate (EAR).",
        "LO4 Value an ordinary annuity and a perpetuity.",
        "LO5 Apply these tools to a simple loan repayment problem.",
        "",
        "Page 1 of 8",
    ],
    [
        "Why money has time value",
        "",
        "A dollar you hold today can be invested and earn a return. Waiting means giving",
        "up that return. This forgone return is the opportunity cost of waiting.",
        "",
        "Two further reasons point the same way. Prices tend to rise over time, so a",
        "future dollar may buy less. A promised future dollar may also not be paid in",
        "full, so it carries risk.",
        "",
        "The interest rate r is the price of time: it is the extra amount a lender asks",
        "for each period in exchange for waiting.",
        "",
        "Page 2 of 8",
    ],
    [
        "Future value of a single cash flow",
        "",
        "FV = PV x (1 + r)^n",
        "PV is the amount today, r is the interest rate per period, n is the number of periods.",
        "",
        "Compound interest means each period's interest is added to the balance, and the",
        "next period's interest is earned on that larger balance: interest on interest.",
        "Do not simply add r x n to 1. That shortcut ignores interest on interest.",
        "",
        "Example: $1,000 invested at 6% per year, compounded annually, for 3 years.",
        "FV = 1,000 x (1.06)^3 = 1,000 x 1.191016 = $1,191.02",
        "",
        "Page 3 of 8",
    ],
    [
        "Present value of a single cash flow",
        "",
        "PV = FV / (1 + r)^n",
        "The factor 1 / (1 + r)^n is called the discount factor. Finding a present value",
        "is called discounting.",
        "",
        "Example: you will receive $2,000 in 2 years. The rate is 8% per year.",
        "PV = 2,000 / (1.08)^2 = 2,000 / 1.1664 = $1,714.68",
        "",
        "A higher rate or a longer wait gives a smaller present value.",
        "",
        "Pages 5 and 6 cover annuities and perpetuities (LO4).",
        "",
        "Page 4 of 8",
    ],
    None,
    None,
    [
        "Compounding more than once a year",
        "",
        "Banks often quote an APR (annual percentage rate) that is compounded m times a year.",
        "The rate per period is APR / m. The effective annual rate is:",
        "EAR = (1 + APR / m)^m - 1",
        "",
        "Example: APR 12%, compounded monthly (m = 12).",
        "EAR = (1.01)^12 - 1 = 0.1268, so 12.68% per year.",
        "More frequent compounding gives a higher EAR for the same APR.",
        "",
        "Loan example (LO5): a $10,000 loan repaid in 3 equal annual payments at 7%.",
        "Using the annuity formula from page 6, the payment is $3,810.52 per year.",
        "",
        "Page 7 of 8",
    ],
    [
        "Summary and common mistakes",
        "",
        "1. Match r and n to the same period. Monthly compounding needs a monthly rate",
        "   and n counted in months.",
        "2. Do not add simple interest when the question says compounded.",
        "3. A PV is always smaller than the matching FV when r is above zero.",
        "4. State the timing of each cash flow before you discount it.",
        "",
        "Quiz 3 (graded, individual) covers pages 1 to 8 of this lecture.",
        "",
        "Page 8 of 8",
    ],
]


def write_markdown(path):
    out = [
        "# DEMO1001 Week 3 lecture (text version)",
        "",
        "虚构课程，材料为本仓库原创，仅作测试。",
        "Fictional course. Original material written for this repository, for testing only.",
        "",
    ]
    for i, page in enumerate(PAGES, 1):
        out.append("--- Page %d ---" % i)
        out.append("")
        if page is None:
            out.append(SCANNED)
        else:
            out.extend(page)
        out.append("")
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(out))


def pdf_escape(s):
    return s.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def text_stream(lines):
    parts = ["BT", "/F1 12 Tf", "15 TL", "72 720 Td"]
    first = True
    for i, line in enumerate(lines):
        size = 16 if i == 0 else 12
        if not first:
            parts.append("T*")
        first = False
        parts.append("/F1 %d Tf" % size)
        parts.append("(%s) Tj" % pdf_escape(line))
    parts.append("ET")
    return "\n".join(parts).encode("ascii")


def scan_image(width=240, height=180, seed=0):
    """A grey 'scanned page' made of faint horizontal bands. No real text."""
    rows = []
    for y in range(height):
        row = bytearray()
        band = (y // 6) % 3 == 0 and 20 < y < height - 20
        for x in range(width):
            v = 235
            if band and 20 < x < width - 20 - ((y * 7 + seed) % 50):
                v = 150 + ((x * 13 + y * 7 + seed) % 40)
            row.append(v)
        rows.append(bytes(row))
    return width, height, zlib.compress(b"".join(rows))


def write_pdf(path):
    objects = []  # list of bytes, object number = index + 1

    def add(body):
        objects.append(body)
        return len(objects)

    font = add(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>")
    pages_num_placeholder = add(b"")  # filled later
    page_nums = []
    for i, page in enumerate(PAGES, 1):
        if page is None:
            w, h, data = scan_image(seed=i)
            img = add(b"<< /Type /XObject /Subtype /Image /Width %d /Height %d "
                      b"/ColorSpace /DeviceGray /BitsPerComponent 8 /Filter /FlateDecode "
                      b"/Length %d >>\nstream\n" % (w, h, len(data)) + data + b"\nendstream")
            content = b"q 468 0 0 600 72 96 cm /Im1 Do Q"
            res = b"<< /XObject << /Im1 %d 0 R >> >>" % img
        else:
            content = text_stream(page)
            res = b"<< /Font << /F1 %d 0 R >> >>" % font
        c = add(b"<< /Length %d >>\nstream\n" % len(content) + content + b"\nendstream")
        p = add(b"<< /Type /Page /Parent %d 0 R /MediaBox [0 0 612 792] /Resources %s /Contents %d 0 R >>"
                % (pages_num_placeholder, res, c))
        page_nums.append(p)
    kids = b" ".join(b"%d 0 R" % n for n in page_nums)
    objects[pages_num_placeholder - 1] = b"<< /Type /Pages /Kids [%s] /Count %d >>" % (kids, len(page_nums))
    info = add(b"<< /Title (DEMO1001 Week 3 lecture, fictional) /Subject (%s) >>" % pdf_escape(NOTICE_EN).encode("ascii"))
    catalog = add(b"<< /Type /Catalog /Pages %d 0 R >>" % pages_num_placeholder)

    buf = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
    offsets = []
    for n, body in enumerate(objects, 1):
        offsets.append(len(buf))
        buf += b"%d 0 obj\n" % n + body + b"\nendobj\n"
    xref = len(buf)
    buf += b"xref\n0 %d\n0000000000 65535 f \n" % (len(objects) + 1)
    for off in offsets:
        buf += b"%010d 00000 n \n" % off
    buf += b"trailer\n<< /Size %d /Root %d 0 R /Info %d 0 R >>\nstartxref\n%d\n%%%%EOF\n" % (
        len(objects) + 1, catalog, info, xref)
    with open(path, "wb") as fh:
        fh.write(bytes(buf))


def main():
    md = os.path.join(HERE, "lecture-week3.md")
    pdf = os.path.join(HERE, "lecture-week3.pdf")
    write_markdown(md)
    write_pdf(pdf)
    print("wrote %s" % md)
    print("wrote %s (%d bytes, %d pages)" % (pdf, os.path.getsize(pdf), len(PAGES)))


if __name__ == "__main__":
    main()
