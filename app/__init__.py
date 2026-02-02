from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
import os

db = SQLAlchemy()

def create_app():
    app = Flask(__name__, instance_relative_config=True)

    # 配置
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(app.instance_path, 'salary.db')
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['JSON_AS_ASCII'] = False  # 支持中文JSON

    # 确保instance文件夹存在
    os.makedirs(app.instance_path, exist_ok=True)

    # 初始化扩展
    db.init_app(app)
    CORS(app)  # 允许跨域访问

    # 注册蓝图
    with app.app_context():
        from app.api import intern_bp, leave_bp, salary_bp
        app.register_blueprint(intern_bp, url_prefix='/api/interns')
        app.register_blueprint(leave_bp, url_prefix='/api/leave')
        app.register_blueprint(salary_bp, url_prefix='/api/salary')

        # 创建数据库表
        db.create_all()

    @app.route('/api/health')
    def health_check():
        return {'code': 200, 'message': 'Server is running'}

    return app
