import ddb_library as dbl
import textwrap

def test_init_from_dict():
    content_dict = {
        'content_type': 'Treasure',
        'id': '12345',
        'book_path': 'book name;chapter name;section name',
        'treasure': [
            (1, '20 GP'),
            (2, 'equipment/1-item'),
            (2, 'magic-items/1-magic-item'),
        ],
    }

    content = dbl.Treasure(**content_dict)
    assert content.to_dict() == content_dict


def test_init_from_html_gold():
    content_html = """
    <p>The treasure contains 20 GP in coins.</p>
    """

    content = dbl.Treasure(
        id='12345', 
        book_path='book name;chapter name;section name',
        html=content_html,
    )
    assert content.to_dict() == {
        'content_type': 'Treasure',
        'id': '12345',
        'book_path': 'book name;chapter name;section name',
        'treasure': [
            (1, '20 GP'),
        ],
    }


def test_init_from_html_item():
    content_html = """
    <p>The treasure contains two <a class="item-tooltip" href="/equipment/1-item">Items</a>.</p>
    """

    content = dbl.Treasure(
        id='12345', 
        book_path='book name;chapter name;section name',
        html=content_html,
    )
    assert content.to_dict() == {
        'content_type': 'Treasure',
        'id': '12345',
        'book_path': 'book name;chapter name;section name',
        'treasure': [
            (2, 'equipment/1-item')
        ],
    }


def test_init_from_html_magic_item():
    content_html = """
    <p>The treasure contains two <a class="magic-item-tooltip" href="/magic-items/1-magic-item">Magic Items</a>.</p>
    """

    content = dbl.Treasure(
        id='12345', 
        book_path='book name;chapter name;section name',
        html=content_html,
    )
    assert content.to_dict() == {
        'content_type': 'Treasure',
        'id': '12345',
        'book_path': 'book name;chapter name;section name',
        'treasure': [
            (2, 'magic-items/1-magic-item')
        ],
    }