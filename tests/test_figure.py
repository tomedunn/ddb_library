import ddb_library as dbl

def test_init_from_dict():
    fig_dict = {
        'content_type': 'Figure',
        'book_path': 'book name; chapter name; section name',
        'url': 'website-url#section-ref',
        'artist': 'artist name',
        'src': 'website-url/image.jpg',
        'caption': 'a test figure for a figure test',
    }

    fig = dbl.Figure(**fig_dict)
    assert fig.to_dict() == fig_dict


def test_init_from_html_no_id():
    fig_html = """
    <figure>
        <span class="artist-credit">Artist Name</span>
        <a href="website-url/image.jpg">
            <img src="website-url/image.jpg">
        </a>
        <figcaption>a test figure for a figure test</figcaption>
    </figure>
    """

    fig = dbl.Figure(url='website-url#section-ref', html=fig_html)
    assert fig.to_dict() == {
        'content_type': 'Figure',
        'book_path': None,
        'url': 'website-url#section-ref',
        'artist': 'Artist Name',
        'src': 'website-url/image.jpg',
        'caption': 'a test figure for a figure test',
    }


def test_init_from_html_no_url():
    fig_html = """
    <figure id="testimage">
        <span class="artist-credit">Artist Name</span>
        <a href="website-url/image.jpg">
            <img src="website-url/image.jpg">
        </a>
        <figcaption>a test figure for a figure test</figcaption>
    </figure>
    """

    fig = dbl.Figure(html=fig_html)
    assert fig.to_dict() == {
        'content_type': 'Figure',
        'book_path': None,
        'url': None,
        'artist': 'Artist Name',
        'src': 'website-url/image.jpg',
        'caption': 'a test figure for a figure test',
    }


def test_init_from_html_with_url():
    fig_html = """
    <figure id="testimage">
        <span class="artist-credit">Artist Name</span>
        <a href="website-url/image.jpg">
            <img src="website-url/image.jpg">
        </a>
        <figcaption>a test figure for a figure test</figcaption>
    </figure>
    """

    fig = dbl.Figure(url='website-url#section-ref', html=fig_html)
    assert fig.to_dict() == {
        'content_type': 'Figure',
        'book_path': None,
        'url': 'website-url#testimage',
        'artist': 'Artist Name',
        'src': 'website-url/image.jpg',
        'caption': 'a test figure for a figure test',
    }


def test_init_from_html_no_figure():
    fig_html = """
    <span class="artist-credit">Artist Name</span>
    <a href="website-url/image.jpg">
        <img src="website-url/image.jpg">
    </a>
    """

    fig = dbl.Figure(url='website-url#section-ref', html=fig_html)
    assert fig.to_dict() == {
        'content_type': 'Figure',
        'book_path': None,
        'url': 'website-url#section-ref',
        'artist': 'Artist Name',
        'src': 'website-url/image.jpg',
        'caption': None,
    }


def test_to_markdown_no_url():
    fig_dict = {
        'content_type': 'Figure',
        'book_path': 'book name;chapter name;section name',
        'url': None,
        'artist': 'artist name',
        'src': 'website-url/image.jpg',
        'caption': 'a test figure for a figure test',
    }

    fig = dbl.Figure(**fig_dict)

    assert fig.to_markdown() == '![](website-url/image.jpg)'


def test_to_markdown_with_url():
    fig_dict = {
        'content_type': 'Figure',
        'book_path': 'book name;chapter name;section name',
        'url': 'website-url#section-ref',
        'artist': 'artist name',
        'src': 'website-url/image.jpg',
        'caption': 'a test figure for a figure test',
    }

    fig = dbl.Figure(**fig_dict)

    assert fig.to_markdown() == '[![](website-url/image.jpg)](website-url#section-ref)'