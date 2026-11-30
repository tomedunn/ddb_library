import ddb_library as dbl
import textwrap

def test_init_from_dict():
    blockquote_dict = {
        'content_type': 'Blockquote',
        'description': [
            'Paragraph text.',
            'Link text.'
        ],
    }

    blockquote = dbl.Blockquote(**blockquote_dict)

    assert blockquote.to_dict() == blockquote_dict


def test_init_from_html():
    blockquote_html = """
    <blockquote>
        <p>Paragraph text.</p>
        <a>Link text.</a>
    </blockquote>
    """

    blockquote = dbl.Blockquote(html=blockquote_html)
    assert blockquote.to_dict() == {
        'content_type': 'Blockquote',
        'description': [
            'Paragraph text.',
            'Link text.'
        ],
    }


def test_to_markdown():
    blockquote_dict = {
        'content_type': 'Blockquote',
        'description': [
            'Paragraph text.',
            'Link text.'
        ],
    }

    blockquote = dbl.Blockquote(**blockquote_dict)
    
    assert blockquote.to_markdown() == textwrap.dedent("""\
    > Paragraph text.  
    > Link text.  """)