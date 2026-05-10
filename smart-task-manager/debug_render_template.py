from app import create_app

app = create_app()
with app.app_context():
    loader = app.jinja_loader
    source, filename, uptodate = loader.get_source(app.jinja_env, 'index.html')
    print('TEMPLATE LENGTH', len(source))
    print('FILENAME', filename)
    print('SOURCE START', repr(source[:400]))
    html = app.jinja_env.from_string(source).render()
    print('RENDER LEN', len(html))
    print('RENDER START', repr(html[:400]))
