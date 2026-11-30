import ddb_library as dbl

def test_init_from_dict():
    list_dict = {
        'content_type': 'List',
        'book_path': 'book name; chapter name; section name',
        'url': 'website-url#section',
        'list_type': 'unordered',
        'list_items': [
            'Item one.',
            'Item two.',
        ],
    }

    content = dbl.List(**list_dict)
    
    assert content.to_dict() == list_dict


def test_init_from_html_ordered():
    list_html = """
    <ol>
        <li>Item one.</li>
        <li>Item two.</li>
    </ol>
    """

    content = dbl.List(html=list_html)
    assert content.to_dict() == {
        'content_type': 'List',
        'book_path': None,
        'url': None,
        'list_type': 'ordered',
        'list_items': [
            'Item one.',
            'Item two.',
        ],
    }


def test_init_from_html_unordered():
    list_html = """
    <ul>
        <li>Item one.</li>
        <li>Item two.</li>
    </ul>
    """

    content = dbl.List(html=list_html)
    assert content.to_dict() == {
        'content_type': 'List',
        'book_path': None,
        'url': None,
        'list_type': 'unordered',
        'list_items': [
            'Item one.',
            'Item two.',
        ],
    }


def test_to_markdown_ordered():
    list_dict = {
        'content_type': 'List',
        'book_path': 'book name; chapter name; section name',
        'url': 'website-url#section',
        'list_type': 'ordered',
        'list_items': [
            'Item one.',
            'Item two.',
        ],
    }

    content = dbl.List(**list_dict)
    
    assert content.to_markdown() == '\n'.join(
        [' 1. Item one.', ' 2. Item two.']
    )


def test_to_markdown_unordered():
    list_dict = {
        'content_type': 'List',
        'book_path': 'book name; chapter name; section name',
        'url': 'website-url#section',
        'list_type': 'unordered',
        'list_items': [
            'Item one.',
            'Item two.',
        ],
    }

    content = dbl.List(**list_dict)
    
    assert content.to_markdown() == '\n'.join(
        [' * Item one.', ' * Item two.']
    )