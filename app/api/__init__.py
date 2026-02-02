from flask import Blueprint

# 创建蓝图
intern_bp = Blueprint('intern', __name__)
leave_bp = Blueprint('leave', __name__)
salary_bp = Blueprint('salary', __name__)

# 导入路由（避免循环导入）
from app.api import intern, leave, salary
