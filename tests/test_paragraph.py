from ddb_library.content_library.paragraph import Paragraph

def test_init_from_dict():
    p_dict = {
        'content_type': 'Paragraph',
        'text': 'some text'
    }
    p = Paragraph(**p_dict)
    assert p.to_dict() == p_dict['text']


def test_init_from_text():
    p = Paragraph(text='some text')
    assert p.to_dict() == 'some text'

    p = Paragraph('some text')
    assert p.to_dict() == 'some text'


def test_to_markdown():
    p = Paragraph(text='some text')
    assert p.to_markdown() == 'some text'


def test_to_str():
    p = Paragraph(text='some text')
    assert p.to_str() == 'some text'