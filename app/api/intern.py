from flask import request, jsonify
from app.api import intern_bp
from app import db
from app.models import Intern
from datetime import datetime, time

@intern_bp.route('', methods=['GET'])
def get_interns():
    """获取所有实习生列表"""
    try:
        status = request.args.get('status', 'active')
        interns = Intern.query.filter_by(status=status).all()

        return jsonify({
            'code': 200,
            'data': [intern.to_dict() for intern in interns],
            'total': len(interns)
        })
    except Exception as e:
        return jsonify({'code': 500, 'message': str(e)}), 500


@intern_bp.route('/<int:intern_id>', methods=['GET'])
def get_intern(intern_id):
    """获取单个实习生信息"""
    try:
        intern = Intern.query.get(intern_id)
        if not intern:
            return jsonify({'code': 404, 'message': '实习生不存在'}), 404

        return jsonify({
            'code': 200,
            'data': intern.to_dict()
        })
    except Exception as e:
        return jsonify({'code': 500, 'message': str(e)}), 500


@intern_bp.route('', methods=['POST'])
def create_intern():
    """创建实习生"""
    try:
        data = request.get_json()

        # 验证必填字段
        required_fields = ['name', 'employee_id', 'daily_salary', 'work_start_time', 'work_end_time', 'entry_date']
        for field in required_fields:
            if field not in data:
                return jsonify({'code': 400, 'message': f'缺少必填字段: {field}'}), 400

        # 检查工号是否已存在
        existing = Intern.query.filter_by(employee_id=data['employee_id']).first()
        if existing:
            return jsonify({'code': 400, 'message': '工号已存在'}), 400

        # 解析时间字段
        work_start_time = datetime.strptime(data['work_start_time'], '%H:%M:%S').time()
        work_end_time = datetime.strptime(data['work_end_time'], '%H:%M:%S').time()
        entry_date = datetime.strptime(data['entry_date'], '%Y-%m-%d').date()

        # 创建实习生
        intern = Intern(
            name=data['name'],
            employee_id=data['employee_id'],
            daily_salary=data['daily_salary'],
            work_start_time=work_start_time,
            work_end_time=work_end_time,
            phone=data.get('phone'),
            department=data.get('department'),
            entry_date=entry_date,
            status='active'
        )

        db.session.add(intern)
        db.session.commit()

        return jsonify({
            'code': 200,
            'message': '创建成功',
            'data': intern.to_dict()
        })
    except ValueError as e:
        return jsonify({'code': 400, 'message': f'日期格式错误: {str(e)}'}), 400
    except Exception as e:
        db.session.rollback()
        return jsonify({'code': 500, 'message': str(e)}), 500


@intern_bp.route('/<int:intern_id>', methods=['PUT'])
def update_intern(intern_id):
    """更新实习生信息"""
    try:
        intern = Intern.query.get(intern_id)
        if not intern:
            return jsonify({'code': 404, 'message': '实习生不存在'}), 404

        data = request.get_json()

        # 更新允许修改的字段
        if 'name' in data:
            intern.name = data['name']
        if 'daily_salary' in data:
            intern.daily_salary = data['daily_salary']
        if 'work_start_time' in data:
            intern.work_start_time = datetime.strptime(data['work_start_time'], '%H:%M:%S').time()
        if 'work_end_time' in data:
            intern.work_end_time = datetime.strptime(data['work_end_time'], '%H:%M:%S').time()
        if 'phone' in data:
            intern.phone = data['phone']
        if 'department' in data:
            intern.department = data['department']
        if 'status' in data:
            intern.status = data['status']

        intern.updated_at = datetime.now()
        db.session.commit()

        return jsonify({
            'code': 200,
            'message': '更新成功',
            'data': intern.to_dict()
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({'code': 500, 'message': str(e)}), 500


@intern_bp.route('/<int:intern_id>', methods=['DELETE'])
def delete_intern(intern_id):
    """删除实习生（软删除）"""
    try:
        intern = Intern.query.get(intern_id)
        if not intern:
            return jsonify({'code': 404, 'message': '实习生不存在'}), 404

        intern.status = 'inactive'
        intern.updated_at = datetime.now()
        db.session.commit()

        return jsonify({
            'code': 200,
            'message': '删除成功'
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({'code': 500, 'message': str(e)}), 500
