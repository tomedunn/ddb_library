import ddb_library as dbl
import textwrap

def test_init_from_dict():
    table_dict = {
        'content_type': 'Table',
        'id': 'test-table',
        'name': 'Test Table',
        'book_path': 'book name; chapter name; section name',
        'url': 'website-url#test-table',
        'head': [
            ['col 1','col 2'],
        ],
        'body': [
            ['row 1, col 1','row 1, col 2'],
            ['row 2, col 1','row 2, col 2'],
        ],
        'body_tags': [
            ['td','td'],
            ['td','td'],
        ]
    }

    table = dbl.Table(**table_dict)
    assert table.to_dict() == table_dict


def test_init_from_html_no_url():
    table_html = """
    <table>
        <caption>
            <h3 id="test-table">Test Table</h3>
        </caption>
        <thead>
            <tr>
                <th>col 1</th>
                <th>col 2</th>
            </tr>
        </thead>
        <tbody>
            <tr>
                <td>row 1, col 1</td>
                <td>row 1, col 2</td>
            </tr>
            <tr>
                <td>row 2, col 1</td>
                <td>row 2, col 2</td>
            </tr>
        </tbody>
    </table>
    """

    table = dbl.Table(html=table_html)
    assert table.to_dict() == {
        'content_type': 'Table',
        'id': 'test-table',
        'name': 'Test Table',
        'book_path': None,
        'url': None,
        'head': [
            ['col 1','col 2'],
        ],
        'body': [
            ['row 1, col 1','row 1, col 2'],
            ['row 2, col 1','row 2, col 2'],
        ],
        'body_tags': [
            ['td','td'],
            ['td','td'],
        ]
    }


def test_init_from_html_with_url():
    table_html = """
    <table>
        <caption>
            <h3 id="test-table">Test Table</h3>
        </caption>
        <thead>
            <tr>
                <th>col 1</th>
                <th>col 2</th>
            </tr>
        </thead>
        <tbody>
            <tr>
                <td>row 1, col 1</td>
                <td>row 1, col 2</td>
            </tr>
            <tr>
                <td>row 2, col 1</td>
                <td>row 2, col 2</td>
            </tr>
        </tbody>
    </table>
    """

    table = dbl.Table(html=table_html, url='website-url#test-section')
    assert table.to_dict() == {
        'content_type': 'Table',
        'id': 'test-table',
        'name': 'Test Table',
        'book_path': None,
        'url': 'website-url#test-table',
        'head': [
            ['col 1','col 2'],
        ],
        'body': [
            ['row 1, col 1','row 1, col 2'],
            ['row 2, col 1','row 2, col 2'],
        ],
        'body_tags': [
            ['td','td'],
            ['td','td'],
        ]
    }


def test_to_markdown_no_name():
    table_dict = {
        'content_type': 'Table',
        'id': 'test-table',
        'name': None,
        'book_path': 'book name; chapter name; section name',
        'url': 'website-url#test-table',
        'head': [
            ['col 1','col 2'],
        ],
        'body': [
            ['row 1, col 1','row 1, col 2'],
            ['row 2, col 1','row 2, col 2'],
        ],
        'body_tags': [
            ['td','td'],
            ['td','td'],
        ]
    }

    table = dbl.Table(**table_dict)
    
    assert table.to_markdown() == textwrap.dedent("""\
    | col 1 | col 2 |
    |:-----|:-----|
    | row 1, col 1 | row 1, col 2 |
    | row 2, col 1 | row 2, col 2 |""")


def test_to_markdown_no_url():
    table_dict = {
        'content_type': 'Table',
        'id': 'test-table',
        'name': 'Test Table',
        'book_path': 'book name; chapter name; section name',
        'url': None,
        'head': [
            ['col 1','col 2'],
        ],
        'body': [
            ['row 1, col 1','row 1, col 2'],
            ['row 2, col 1','row 2, col 2'],
        ],
        'body_tags': [
            ['td','td'],
            ['td','td'],
        ]
    }

    table = dbl.Table(**table_dict)
    
    assert table.to_markdown() == textwrap.dedent("""\
    ### Test Table
    | col 1 | col 2 |
    |:-----|:-----|
    | row 1, col 1 | row 1, col 2 |
    | row 2, col 1 | row 2, col 2 |""")


def test_to_markdown_with_url():
    table_dict = {
        'content_type': 'Table',
        'id': 'test-table',
        'name': 'Test Table',
        'book_path': 'book name; chapter name; section name',
        'url': 'website-url#test-table',
        'head': [
            ['col 1','col 2'],
        ],
        'body': [
            ['row 1, col 1','row 1, col 2'],
            ['row 2, col 1','row 2, col 2'],
        ],
        'body_tags': [
            ['td','td'],
            ['td','td'],
        ]
    }

    table = dbl.Table(**table_dict)
    
    assert table.to_markdown() == textwrap.dedent("""\
    ### [Test Table](website-url#test-table)
    | col 1 | col 2 |
    |:-----|:-----|
    | row 1, col 1 | row 1, col 2 |
    | row 2, col 1 | row 2, col 2 |""")