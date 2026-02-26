TEMPLATE_HEAD = '''<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <style type="text/css">
        table {
            border: 1px solid #000000;
            border-collapse: collapse;
        }

        td {
            border: 1px solid #6c757d;
            /* padding: 0 10px; */
        }

        .subtitle {
            font-weight: bold;
        }
        /*
        body {
            background-color: #cfe2ff;
        }
        */
    </style>
</head>
<body>
    <center>'''
TEMPLATE_TABLE_HEAD = '''<table width="{}%">'''
TEMPLATE_TD_TITLE = '''<td colspan="{column_count}" align="center">
    <h3>{title}</h3>
</td>
'''
TEMPLATE_TD_SUBTITLE = '''<td class="subtitle">{}</td>'''
TEMPLATE_TD_BOLD = '''<td><b>{}</b></td>'''
TEMPLATE_TD = '''<td>{}</td>'''
TEMPLATE_TR_HEAD = '''<tr>'''
TEMPLATE_TR_TAIL = '''</tr>'''
TEMPLATE_TAIL = '''</table>
    </center>
</body>
</html>
'''


class HtmlTable:

    def __init__(self, column_count: int) -> None:
        self._column_count = column_count
        self._cell_index = 0
        self._data_list = []

    def _append_tr(self,
                   tr_list: list,
                   value,
                   is_subtitle=False,
                   is_bold=False):
        if is_subtitle:
            td = TEMPLATE_TD_SUBTITLE
        elif is_bold:
            td = TEMPLATE_TD_BOLD
        else:
            td = TEMPLATE_TD
        td = td.format(value)
        if tr_list:
            tr_list.insert(-1, td)
        else:
            tr_list.append(TEMPLATE_TR_HEAD)
            tr_list.append(td)
            tr_list.append(TEMPLATE_TR_TAIL)

    def add_title(self, title):
        title = TEMPLATE_TD_TITLE.format(column_count=self._column_count,
                                         title=title)
        self._data_list.append([TEMPLATE_TR_HEAD, title, TEMPLATE_TR_TAIL])
        self._cell_index += self._column_count

    def add_cell(self, value, is_subtitle=False, is_bold=False):
        if self._cell_index % self._column_count == 0:
            tr_list = []
            self._data_list.append(tr_list)
        else:
            tr_list = self._data_list[-1]
        self._append_tr(tr_list, value, is_subtitle, is_bold)
        self._cell_index += 1

    def to_html(self, width=100):
        html = TEMPLATE_HEAD + TEMPLATE_TABLE_HEAD.format(width)
        for tr_list in self._data_list:
            for item in tr_list:
                html += item
        html += TEMPLATE_TAIL
        return html

    def to_html_file(self, name):
        with open(name, 'w', encoding='utf-8') as f:
            f.write(self.to_html(width=90))


if __name__ == '__main__':
    COLUMN_NUM = 5
    tab = HtmlTable(COLUMN_NUM)
    tab.add_title('Bert Test')
    for i in range(100):
        tab.add_cell(i)
    with open('tab.html', 'w') as f:
        f.write(tab.to_html())
