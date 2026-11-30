import ddb_library as dbl

def test_init_from_dict():
    content_dict = {
        'content_type': 'Option',
        'name': 'Option Name',
        'description': [
            'Paragraph 1.',
            'Paragraph 2.',
        ],
    }

    content = dbl.Option(**content_dict)
    
    assert content.to_dict() == content_dict


def test_to_markdown():
    content_dict = {
        'content_type': 'Option',
        'book_path': 'book name; chapter name; section name',
        'url': 'website-url#section',
        'name': 'Option Name.',
        'description': [
            'Paragraph 1.',
            'Paragraph 2.',
        ],
    }

    content = dbl.Option(**content_dict)
    
    assert content.to_markdown() == '\n'.join(
        ['**Option Name.** Paragraph 1.  ', 'Paragraph 2.']
    )