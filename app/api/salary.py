from flask import request, jsonify
from app.api import salary_bp
from app.models import Intern
from app.utils.calculator import SalaryCalculator
from datetime import datetime

@salary_bp.route('/realtime', methods=['GET'])
def get_realtime_salary():
    """获取实时薪资（精确到秒）"""
    try:
        intern_id = request.args.get('intern_id', type=int)
        if not intern_id:
            return jsonify({'code': 400, 'message': '缺少实习生ID'}), 400

        intern = Intern.query.get(intern_id)
        if not intern:
            return jsonify({'code': 404, 'message': '实习生不存在'}), 404

        # 计算实时薪资
        result = SalaryCalculator.calculate_realtime_salary(intern)

        return jsonify({
            'code': 200,
            'data': result
        })
    except Exception as e:
        return jsonify({'code': 500, 'message': str(e)}), 500


@salary_bp.route('/hourly', methods=['GET'])
def get_hourly_progress():
    """获取指定日期的每小时薪资进度"""
    try:
        intern_id = request.args.get('intern_id', type=int)
        target_date = request.args.get('date')  # 格式: YYYY-MM-DD

        if not intern_id:
            return jsonify({'code': 400, 'message': '缺少实习生ID'}), 400

        intern = Intern.query.get(intern_id)
        if not intern:
            return jsonify({'code': 404, 'message': '实习生不存在'}), 404

        # 解析日期
        if target_date:
            date_obj = datetime.strptime(target_date, '%Y-%m-%d').date()
        else:
            date_obj = None

        # 计算每小时进度
        result = SalaryCalculator.calculate_daily_progress(intern, date_obj)

        return jsonify({
            'code': 200,
            'data': result
        })
    except ValueError as e:
        return jsonify({'code': 400, 'message': f'日期格式错误: {str(e)}'}), 400
    except Exception as e:
        return jsonify({'code': 500, 'message': str(e)}), 500


@salary_bp.route('/monthly', methods=['GET'])
def get_monthly_salary():
    """获取指定月份的薪资统计"""
    try:
        intern_id = request.args.get('intern_id', type=int)
        year = request.args.get('year', type=int)
        month = request.args.get('month', type=int)

        if not intern_id:
            return jsonify({'code': 400, 'message': '缺少实习生ID'}), 400

        if not year or not month:
            # 默认使用当前月份
            now = datetime.now()
            year = year or now.year
            month = month or now.month

        if month < 1 or month > 12:
            return jsonify({'code': 400, 'message': '月份必须在1-12之间'}), 400

        intern = Intern.query.get(intern_id)
        if not intern:
            return jsonify({'code': 404, 'message': '实习生不存在'}), 404

        # 计算月度薪资
        result = SalaryCalculator.calculate_monthly_salary(intern, year, month)

        return jsonify({
            'code': 200,
            'data': result
        })
    except Exception as e:
        return jsonify({'code': 500, 'message': str(e)}), 500


@salary_bp.route('/yearly', methods=['GET'])
def get_yearly_salary():
    """获取指定年份的薪资统计（按月）"""
    try:
        intern_id = request.args.get('intern_id', type=int)
        year = request.args.get('year', type=int)

        if not intern_id:
            return jsonify({'code': 400, 'message': '缺少实习生ID'}), 400

        if not year:
            year = datetime.now().year

        intern = Intern.query.get(intern_id)
        if not intern:
            return jsonify({'code': 404, 'message': '实习生不存在'}), 404

        # 计算全年每个月的薪资
        monthly_data = []
        total_salary = 0
        total_work_days = 0
        total_leave_days = 0

        for month in range(1, 13):
            month_result = SalaryCalculator.calculate_monthly_salary(intern, year, month)
            monthly_data.append(month_result)
            total_salary += month_result['total_salary']
            total_work_days += month_result['work_days']
            total_leave_days += month_result['leave_days']

        return jsonify({
            'code': 200,
            'data': {
                'year': year,
                'monthly_data': monthly_data,
                'total_salary': round(total_salary, 2),
                'total_work_days': total_work_days,
                'total_leave_days': total_leave_days
            }
        })
    except Exception as e:
        return jsonify({'code': 500, 'message': str(e)}), 500
