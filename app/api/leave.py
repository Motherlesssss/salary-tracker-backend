from flask import request, jsonify
from app.api import leave_bp
from app import db
from app.models import LeaveRecord, Intern
from datetime import datetime

@leave_bp.route('', methods=['GET'])
def get_leave_records():
    """获取请假记录"""
    try:
        intern_id = request.args.get('intern_id', type=int)
        if not intern_id:
            return jsonify({'code': 400, 'message': '缺少实习生ID'}), 400

        # 可选的日期筛选
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')

        query = LeaveRecord.query.filter_by(intern_id=intern_id)

        if start_date:
            start = datetime.strptime(start_date, '%Y-%m-%d').date()
            query = query.filter(LeaveRecord.leave_date >= start)

        if end_date:
            end = datetime.strptime(end_date, '%Y-%m-%d').date()
            query = query.filter(LeaveRecord.leave_date <= end)

        records = query.order_by(LeaveRecord.leave_date.desc()).all()

        return jsonify({
            'code': 200,
            'data': [record.to_dict() for record in records],
            'total': len(records)
        })
    except Exception as e:
        return jsonify({'code': 500, 'message': str(e)}), 500


@leave_bp.route('', methods=['POST'])
def create_leave_record():
    """添加请假记录"""
    try:
        data = request.get_json()

        # 验证必填字段
        if 'intern_id' not in data or 'leave_date' not in data:
            return jsonify({'code': 400, 'message': '缺少必填字段'}), 400

        intern_id = data['intern_id']
        leave_date = datetime.strptime(data['leave_date'], '%Y-%m-%d').date()

        # 验证实习生是否存在
        intern = Intern.query.get(intern_id)
        if not intern:
            return jsonify({'code': 404, 'message': '实习生不存在'}), 404

        # 检查该日期是否已有请假记录
        existing = LeaveRecord.query.filter_by(
            intern_id=intern_id,
            leave_date=leave_date
        ).first()

        if existing:
            return jsonify({'code': 400, 'message': '该日期已有请假记录'}), 400

        # 创建请假记录
        leave_record = LeaveRecord(
            intern_id=intern_id,
            leave_date=leave_date,
            reason=data.get('reason', '')
        )

        db.session.add(leave_record)
        db.session.commit()

        return jsonify({
            'code': 200,
            'message': '请假记录添加成功',
            'data': leave_record.to_dict()
        })
    except ValueError as e:
        return jsonify({'code': 400, 'message': f'日期格式错误: {str(e)}'}), 400
    except Exception as e:
        db.session.rollback()
        return jsonify({'code': 500, 'message': str(e)}), 500


@leave_bp.route('/<int:record_id>', methods=['DELETE'])
def delete_leave_record(record_id):
    """删除请假记录"""
    try:
        record = LeaveRecord.query.get(record_id)
        if not record:
            return jsonify({'code': 404, 'message': '请假记录不存在'}), 404

        db.session.delete(record)
        db.session.commit()

        return jsonify({
            'code': 200,
            'message': '删除成功'
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({'code': 500, 'message': str(e)}), 500


@leave_bp.route('/batch', methods=['POST'])
def create_batch_leave():
    """批量添加请假记录（连续多天）"""
    try:
        data = request.get_json()

        if 'intern_id' not in data or 'start_date' not in data or 'end_date' not in data:
            return jsonify({'code': 400, 'message': '缺少必填字段'}), 400

        intern_id = data['intern_id']
        start_date = datetime.strptime(data['start_date'], '%Y-%m-%d').date()
        end_date = datetime.strptime(data['end_date'], '%Y-%m-%d').date()
        reason = data.get('reason', '')

        if end_date < start_date:
            return jsonify({'code': 400, 'message': '结束日期不能早于开始日期'}), 400

        # 验证实习生是否存在
        intern = Intern.query.get(intern_id)
        if not intern:
            return jsonify({'code': 404, 'message': '实习生不存在'}), 404

        # 批量创建请假记录
        created_records = []
        current_date = start_date

        while current_date <= end_date:
            # 检查是否已存在
            existing = LeaveRecord.query.filter_by(
                intern_id=intern_id,
                leave_date=current_date
            ).first()

            if not existing:
                leave_record = LeaveRecord(
                    intern_id=intern_id,
                    leave_date=current_date,
                    reason=reason
                )
                db.session.add(leave_record)
                created_records.append(current_date.strftime('%Y-%m-%d'))

            current_date += datetime.timedelta(days=1)

        db.session.commit()

        return jsonify({
            'code': 200,
            'message': f'成功添加 {len(created_records)} 条请假记录',
            'data': {'created_dates': created_records}
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({'code': 500, 'message': str(e)}), 500
