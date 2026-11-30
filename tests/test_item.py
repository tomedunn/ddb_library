import ddb_library as dbl
import textwrap

def test_init_from_dict():
    content_dict = {
        'content_type': 'Item',
        'id': '12345-item-name',
        'name': 'Item Name',
        'book_path': 'book name; chapter name; section name',
        'url': 'website-url#section-ref',
        'description': [
            'Paragraph 1.',
            'Paragraph 2.',
        ],
        'figure': {
            'content_type': 'Figure',
            'book_path': 'book name; chapter name; section name',
            'url': 'website-url#section-ref',
            'artist': 'artist name',
            'src': 'website-url/image.jpg',
            'caption': 'a test figure for a figure test',
        },
    }

    content = dbl.Item(**content_dict)
    
    assert content.to_dict() == content_dict


def test_to_markdown_no_figure():
    content_dict = {
        'content_type': 'Item',
        'id': '12345-item-name',
        'name': 'Item Name',
        'book_path': 'book name; chapter name; section name',
        'url': 'website-url#section-ref',
        'description': [
            'Paragraph 1.',
            'Paragraph 2.',
        ],
    }

    content = dbl.Item(**content_dict)
    
    assert content.to_markdown() == textwrap.dedent("""\
    ### [Item Name](website-url#section-ref)
    Paragraph 1.

    Paragraph 2.
    """)


def test_to_markdown_with_figure():
    content_dict = {
        'content_type': 'Item',
        'id': '12345-item-name',
        'name': 'Item Name',
        'book_path': 'book name; chapter name; section name',
        'url': 'website-url#section-ref',
        'description': [
            'Paragraph 1.',
            'Paragraph 2.',
        ],
        'figure': {
            'content_type': 'Figure',
            'book_path': 'book name; chapter name; section name',
            'url': 'website-url#section-ref',
            'artist': 'artist name',
            'src': 'website-url/image.jpg',
            'caption': 'a test figure for a figure test',
        },
    }

    content = dbl.Item(**content_dict)
    
    assert content.to_markdown() == textwrap.dedent("""\
    ### [Item Name](website-url#section-ref)
    Paragraph 1.

    Paragraph 2.
    
    [![](website-url/image.jpg)](website-url#section-ref)
    """)