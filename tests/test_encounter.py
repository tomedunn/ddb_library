import ddb_library as dbl
import textwrap

def test_init_from_dict():
    content_dict = {
        'content_type': 'Encounter',
        'id': '12345',
        'book_path': 'book name;chapter name;section name',
        'type': 'combat',
        'allies': [
            [1, "ally-id", 200]
        ],
        'bystanders': [
            [1, "bystander-id", 200]
        ],
        'enemies': [
            [1, "enemy-id", 200]
        ],
    }

    content = dbl.Encounter(**content_dict)
    
    assert content.to_dict() == content_dict


def test_init_from_html():
    content_html = textwrap.dedent("""
    <p>
        Three <a class=\"tooltip-hover monster-tooltip\" href=\"/monsters/1-bandit\">bandits</a> and a <a class=\"tooltip-hover monster-tooltip\" href=\"/monsters/2-bandit-captain\">bandit captain</a> attack the party.
    </p>
    """)

    content = dbl.Encounter(id='12345', html=content_html)
    assert content.to_dict() == {
        'content_type': 'Encounter',
        'id': '12345',
        'book_path': None,
        'type': None,
        'allies': [],
        'bystanders': [],
        'enemies': [
            (3, '1-bandit', None),
            (1, '2-bandit-captain', None)
        ],
    }


def test_apply_xp_dict():
    content = dbl.Encounter(**{
        'content_type': 'Encounter',
        'id': '12345',
        'book_path': None,
        'type': None,
        'allies': [(1, '1-ally', None)],
        'bystanders': [(1, '2-bystander', None)],
        'enemies': [(1, '3-enemy', None)],
    })

    content.apply_xp_dict({
        '1-ally': 100,
        '2-bystander': 0,
        '3-enemy': 450,
    })

    assert content.to_dict() == {
        'content_type': 'Encounter',
        'id': '12345',
        'book_path': None,
        'type': None,
        'allies': [(1, '1-ally', 100)],
        'bystanders': [(1, '2-bystander', 0)],
        'enemies': [(1, '3-enemy', 450)],
    }


def test_all_creatures_have_xp():
    content = dbl.Encounter(**{
        'content_type': 'Encounter',
        'id': '12345',
        'book_path': None,
        'type': None,
        'allies': [(1, '1-ally', 100)],
        'bystanders': [(1, '2-bystander', None)],
        'enemies': [(1, '3-enemy', 100),(1, '4-enemy', None)],
    })

    assert content.all_creatures_have_xp(['allies']) == True
    assert content.all_creatures_have_xp(['bystanders']) == False
    assert content.all_creatures_have_xp(['enemies']) == False
    assert content.all_creatures_have_xp() == False


def test_enemy_xp_adjusted_total():
    content = dbl.Encounter(**{
        'content_type': 'Encounter',
        'id': '12345',
        'book_path': None,
        'type': None,
        'enemies': [(1, '3-enemy', 100),(1, '2-enemy', 200)],
    })

    assert content.enemy_xp_adjusted_total(2*[1], rules='2014') == 600
    assert content.enemy_xp_adjusted_total(4*[1], rules='2014') == 450
    assert content.enemy_xp_adjusted_total(6*[1], rules='2014') == 300

    assert content.enemy_xp_adjusted_total(2*[1], rules='2024') == 300
    assert content.enemy_xp_adjusted_total(4*[1], rules='2024') == 300
    assert content.enemy_xp_adjusted_total(6*[1], rules='2024') == 300
