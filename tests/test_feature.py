import ddb_library as dbl

def test_init_from_dict():
    content_dict = {
        'content_type': 'Feature',
        'name': 'Feature Name',
        'description': [
            'Paragraph 1.',
            'Paragraph 2.',
        ],
    }

    content = dbl.Feature(**content_dict)
    
    assert content.to_dict() == content_dict


def test_to_markdown():
    content_dict = {
        'content_type': 'Feature',
        'book_path': 'book name; chapter name; section name',
        'url': 'website-url#section',
        'name': 'Feature Name.',
        'description': [
            'Paragraph 1.',
            'Paragraph 2.',
        ],
    }

    content = dbl.Feature(**content_dict)
    
    assert content.to_markdown() == '\n'.join(
        ['_**Feature Name.**_ Paragraph 1.  ', 'Paragraph 2.']
    )