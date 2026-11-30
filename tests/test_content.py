from ddb_library.content_library.content import Content

def test_init():
    content_dict = {
        'content_type': 'Content',
        'id': '12345',
        'book_path': 'book name;chapter name;section name',
    }
    content = Content(**content_dict)
    assert content.to_dict() == content_dict

def test_book():
    content = Content(
        id='12345',
        book_path='book name;chapter name;section name',
    )
    assert content.book() == 'book name'

def test_book_path_list():
    content = Content(
        id='12345',
        book_path='book name;chapter name;section name',
    )
    assert content.book_path_list() == ['book name','chapter name','section name']