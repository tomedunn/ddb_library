import ddb_library as dbl
import textwrap

def test_init_from_dict():
    content_dict = {
        'content_type': 'Spell',
        'id': '12345-spell-name',
        'name': 'Spell Name',
        'url': 'website-url#section-ref',
        'book_path': 'book name; chapter name; section name',
        'level': 'Level 1',
        'school': 'Abjuration',
        'casting_time': 'Action',
        'range': 'Self',
        'components': 'V',
        'duration': 'Instantaneous',
        'description': [
            'You cast a spell that does a thing.'
        ],
        'figure': None
    }

    content = dbl.Spell(**content_dict)
    
    assert content.to_dict() == content_dict


def test_to_markdown():
    content_dict = {
        'content_type': 'Spell',
        'id': '12345-spell-name',
        'name': 'Spell Name',
        'url': 'website-url#section-ref',
        'book_path': 'book name; chapter name; section name',
        'level': 'Level 1',
        'school': 'Abjuration',
        'casting_time': 'Action',
        'range': 'Self',
        'components': 'V',
        'duration': 'Instantaneous',
        'description': [
            'You cast a spell that does a thing.'
        ],
        'figure': None
    }

    content = dbl.Spell(**content_dict)
    
    assert content.to_markdown() == textwrap.dedent("""\
    ### [Spell Name](website-url#section-ref)
    _Level 1 Abjuration_  
    **Casting Time:** Action  
    **Range:** Self  
    **Components:** V  
    **Duration:** Instantaneous  

    You cast a spell that does a thing.
    """)