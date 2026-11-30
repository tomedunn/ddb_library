import ddb_library as dbl
import textwrap

def test_init_from_dict():
    content_dict = {
        'content_type': 'Monster',
        'id': '12345-monster-name',
        'name': 'Monster Name',
        'url': 'website-url#section-ref',
        'book_path': 'book name;chapter name;section name',
        'size': 'Medium',
        'type': 'Beast',
        'subtype': None,
        'alignment': 'Unaligned',
        'armor class': '12',
        'initiative': 2,
        'hit points': '19 (3d8 + 6)',
        'speed': {
            'Walk': '30 ft.',
            'Climb': '30 ft.'
        },
        'ability scores': {
            'Strength': 16,
            'Dexterity': 14,
            'Constitution': 14,
            'Intelligence': 6,
            'Wisdom': 12,
            'Charisma': 7
        },
        'saving throws': {},
        'skills': {
            'Athletics': 5,
            'Perception': 3
        },
        'damage vulnerabilities': None,
        'damage resistances': None,
        'damage immunities': None,
        'condition immunities': None,
        'gear': None,
        'senses': {
            'Passive Perception': 13
        },
        'languages': 'none',
        'challenge': '1/2',
        'xp': 100,
        'proficiency bonus': 2,
        'traits': [],
        'actions': [
            {
                'content_type': 'Feature',
                'name': 'Multiattack.',
                'description': [
                    'The ape makes two Fist attacks.'
                ]
            },
            {
                'content_type': 'Feature',
                'name': 'Fist.',
                'description': [
                    'Melee Attack Roll: +5, reach 5 ft. Hit: 5 (1d4 + 3) Bludgeoning damage.'
                ]
            },
            {
                'content_type': 'Feature',
                'name': 'Rock (Recharge 6).',
                'description': [
                    'Ranged Attack Roll: +5, range 25/50 ft. Hit: 10 (2d6 + 3) Bludgeoning damage.'
                ]
            }
        ],
        'bonus actions': [],
        'reactions': [],
        'legendary actions': [],
        'mythic actions': [],
        'roleplaying information': [],
        'figure': None
    }

    content = dbl.Monster(**content_dict)
    
    assert content.to_dict() == content_dict


def test_init_from_html():
    content_html = """
    <div class="stat-block">
        <h3 id="monster-ref">
            <a class="tooltip-hover monster-tooltip" href="/monsters/12345-monster-name">Monster Name</a>
        </h3>
        <p>Medium Beast, Unaligned</p>
        <p><strong>AC</strong> 14 <strong>Initiative</strong> +3 (13)</p>
        <p><strong>HP</strong> 16 (3d8 + 3)</p>
        <p><strong>Speed</strong> 30 ft., Swim 30 ft.</p>
        <div class="stats">
            <table class="physical abilities-saves">
                <thead>
                    <tr>
                        <th>Ability</th><th>Score</th><th>Mod</th><th>Save</th>
                    </tr>
                </thead>
                <tbody>
                    <tr>
                        <th>Str</th><td>10</td><td>+0</td><td>+0</td>
                    </tr>
                    <tr>
                        <th>Dex</th><td>8</td><td>-1</td><td>-1</td>
                    </tr>
                    <tr>
                        <th>Con</th><td>12</td><td>+1</td><td>+1</td>
                    </tr>
                </tbody>
            </table>
            <table class="mental abilities-saves">
                <thead>
                    <tr>
                        <th>Ability</th><th>Score</th><th>Mod</th><th>Save</th>
                    </tr>
                </thead>
                <tbody>
                    <tr>
                        <th>Int</th><td>10</td><td>+0</td><td>+2</td>
                    </tr>
                    <tr>
                        <th>Wis</th><td>8</td><td>-1</td><td>+1</td>
                    </tr>
                    <tr>
                        <th>Cha</th><td>12</td><td>+1</td><td>+3</td>
                    </tr>
                </tbody>
            </table>
        </div>
        <p><strong>Skills</strong> Athletics +2, Perception +1</p>
        <p><strong>Vulnerabilities</strong> Fire</p>
        <p><strong>Resistances</strong> Cold, Psychic</p>
        <p><strong>Immunities</strong> Poison; Exhaustion, Paralyzed</p>
        <p><strong>Senses</strong> Passive Perception 11</p>
        <p><strong>Languages</strong> None</p>
        <p><strong>CR</strong> 1/2 (XP 100; PB +2)</p>
        <p class="monster-header">Actions</p>
        <p><strong><em>Feature Name.</em></strong> <em>Melee Attack Roll:</em> +5, reach 5 ft. <em>Hit:</em> 5 (1d4 + 3) Bludgeoning damage.</p>
        <figure id="testimage">
            <span class="artist-credit">Artist Name</span>
            <a href="website-url/image.jpg">
                <img src="website-url/image.jpg">
            </a>
            <figcaption>a test figure for a figure test</figcaption>
        </figure>
    </div>
    """

    content = dbl.Monster(
        url='website-url#monster-ref',
        book_path='book name;chapter name;section name',
        html=content_html,
        debugging=True,
    )
    assert content.to_dict() == {
        'content_type': 'Monster',
        'id': '12345-monster-name',
        'name': 'Monster Name',
        'url': 'website-url#monster-ref',
        'book_path': 'book name;chapter name;section name',
        'size': 'Medium',
        'type': 'Beast',
        'subtype': None,
        'alignment': 'Unaligned',
        'armor class': '14',
        'initiative': 3,
        'hit points': '16 (3d8 + 3)',
        'speed': {
            'Walk': '30 ft.',
            'Swim': '30 ft.'
        },
        'ability scores': {
            'Strength': 10,
            'Dexterity': 8,
            'Constitution': 12,
            'Intelligence': 10,
            'Wisdom': 8,
            'Charisma': 12
        },
        'saving throws': {
            'Intelligence': 2,
            'Wisdom': 1,
            'Charisma': 3
        },
        'skills': {
            'Athletics': 2,
            'Perception': 1
        },
        'damage vulnerabilities': 'fire',
        'damage resistances': 'cold, psychic',
        'damage immunities': 'poison',
        'condition immunities': 'exhaustion, paralyzed',
        'gear': None,
        'senses': {
            'Passive Perception': 11
        },
        'languages': 'none',
        'challenge': '1/2',
        'xp': 100,
        'proficiency bonus': 2,
        'traits': [],
        'actions': [
            {
                'content_type': 'Feature',
                'name': 'Feature Name.',
                'description': [
                    'Melee Attack Roll: +5, reach 5 ft. Hit: 5 (1d4 + 3) Bludgeoning damage.'
                ]
            }
        ],
        'bonus actions': [],
        'reactions': [],
        'legendary actions': [],
        'mythic actions': [],
        'roleplaying information': [],
        'figure': {
            'content_type': 'Figure',
            'book_path': None,
            'url': None,
            'artist': 'Artist Name',
            'src': 'website-url/image.jpg',
            'caption': 'a test figure for a figure test',
        }
    }



def test_to_markdown():
    content_dict = content_dict = {
        'content_type': 'Monster',
        'id': '12345-monster-name',
        'name': 'Monster Name',
        'url': 'website-url#section-ref',
        'book_path': 'book name;chapter name;section name',
        'size': 'Medium',
        'type': 'Beast',
        'subtype': None,
        'alignment': 'Unaligned',
        'armor class': '12',
        'initiative': 2,
        'hit points': '19 (3d8 + 6)',
        'speed': {
            'Walk': '30 ft.',
            'Climb': '30 ft.'
        },
        'ability scores': {
            'Strength': 16,
            'Dexterity': 14,
            'Constitution': 14,
            'Intelligence': 6,
            'Wisdom': 12,
            'Charisma': 7
        },
        'saving throws': {},
        'skills': {
            'Athletics': 5,
            'Perception': 3
        },
        'damage vulnerabilities': None,
        'damage resistances': None,
        'damage immunities': None,
        'condition immunities': None,
        'gear': None,
        'senses': {
            'Passive Perception': 13
        },
        'languages': 'none',
        'challenge': '1/2',
        'xp': 100,
        'proficiency bonus': 2,
        'traits': [],
        'actions': [
            {
                'content_type': 'Feature',
                'name': 'Multiattack.',
                'description': [
                    'The monster makes two Fist attacks.'
                ]
            },
            {
                'content_type': 'Feature',
                'name': 'Fist.',
                'description': [
                    'Melee Attack Roll: +5, reach 5 ft. Hit: 5 (1d4 + 3) Bludgeoning damage.'
                ]
            },
            {
                'content_type': 'Feature',
                'name': 'Rock (Recharge 6).',
                'description': [
                    'Ranged Attack Roll: +5, range 25/50 ft. Hit: 10 (2d6 + 3) Bludgeoning damage.'
                ]
            }
        ],
        'bonus actions': [],
        'reactions': [],
        'legendary actions': [],
        'mythic actions': [],
        'roleplaying information': [],
        'figure': None
    }

    content = dbl.Monster(**content_dict)
    
    assert content.to_markdown() == textwrap.dedent("""\
    ### [Monster Name](website-url#section-ref)
    _Medium Beast, Unaligned_  
    **Armor Class** 12  
    **Initiative** +2  
    **Hit Points** 19 (3d8 + 6)  
    **Speed** 30 ft., Climb 30 ft.  

    | Ability | Score | Mod | Save |
    |:-------:|------:|:---:|:----:|
    | **STR** |  16 |   +3 |    +3 |
    | **DEX** |  14 |   +2 |    +2 |
    | **CON** |  14 |   +2 |    +2 |
    | **INT** |   6 |   -2 |    -2 |
    | **WIS** |  12 |   +1 |    +1 |
    | **CHA** |   7 |   -1 |    -1 |

    **Skills** Athletics +5, Perception +3  
    **Senses** ; Passive Perception 13  
    **Languages** none  
    **CR** 1/2 (XP 100; PB +2)  

    #### Actions
    _**Multiattack.**_ The monster makes two Fist attacks.

    _**Fist.**_ Melee Attack Roll: +5, reach 5 ft. Hit: 5 (1d4 + 3) Bludgeoning damage.

    _**Rock (Recharge 6).**_ Ranged Attack Roll: +5, range 25/50 ft. Hit: 10 (2d6 + 3) Bludgeoning damage.
    
    """)