import ddb_library as dbl

def test_init_from_dict():
    p_dict = {
        'content_type': 'Paragraph',
        'text': 'some text'
    }
    p = dbl.Paragraph(**p_dict)
    assert p.to_dict() == p_dict['text']


def test_init_from_text():
    p = dbl.Paragraph(text='some text')
    assert p.to_dict() == 'some text'

    p = dbl.Paragraph('some text')
    assert p.to_dict() == 'some text'


def test_to_markdown():
    p = dbl.Paragraph(text='some text')
    assert p.to_markdown() == 'some text'


def test_to_str():
    p = dbl.Paragraph(text='some text')
    assert p.to_str() == 'some text'