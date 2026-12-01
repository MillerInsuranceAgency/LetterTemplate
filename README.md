# LetterTemplate

Customer letter template for James Miller Insurance Agency, Inc., sized for the agency's double-window envelope (10 1/2" x 4 1/16").

- `AA_Letter_Jamesv4.docx`: the template. The return address and To address are fixed boxes over the envelope windows. Letter text starts at 3.9", below the top fold. Fold marks print on the left edge at 3 2/3" and 7 1/3". Turn on Show/Hide ¶ in Word to see the window outlines; they don't print.
- `fillLetter.py`: fills the template.
  `python3 fillLetter.py AA_Letter_Jamesv4.docx out.docx "Name|Street|City, ST ZIP" "Name," "Paragraph 1|Paragraph 2"`
- `source/`: the original v2 template and the script that built v4 from it. Window and fold measurements are at the top of `buildTemplate.py`.
