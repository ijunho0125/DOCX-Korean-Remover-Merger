from docx import Document

doc = Document()
doc.add_heading('Test Document', 0)
p = doc.add_paragraph('This is English text. ')
p.add_run('이것은 한국어 텍스트입니다.').bold = True
p.add_run(' More English.')

table = doc.add_table(rows=1, cols=2)
table.cell(0, 0).text = 'English'
table.cell(0, 1).text = '한국어'

doc.save('test_sample.docx')
print("Created test_sample.docx")
