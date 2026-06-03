from flask import Flask
import os
import logging

def create_app():
    # Configurar logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s [%(levelname)s] %(name)s: %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    base_dir = os.path.abspath(os.path.dirname(os.path.dirname(__file__)))
    app = Flask(__name__,
              template_folder=os.path.join(base_dir, 'templates'),
              static_folder=os.path.join(base_dir, 'static'),
              static_url_path='/static')
    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY') or os.urandom(24).hex()
    
    if app.debug:
        app.config['DEBUG_TB_INTERCEPT_REDIRECTS'] = False
        from flask_debugtoolbar import DebugToolbarExtension
        DebugToolbarExtension(app)
    
    # Register main blueprint
    from app.routes import main
    app.register_blueprint(main)
    
    # Register auth
    from app.routes.auth import auth
    app.register_blueprint(auth, url_prefix='/api/auth')
    
    # Register favoritos
    from app.routes.favoritos import favoritos_bp
    app.register_blueprint(favoritos_bp, url_prefix='/api/favoritos')
    
    return app