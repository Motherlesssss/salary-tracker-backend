from datetime import datetime, date, time, timedelta
from app.models import Intern, LeaveRecord

class SalaryCalculator:
    """实时薪资计算器（精确到秒）"""

    @staticmethod
    def calculate_work_seconds_per_day(work_start_time, work_end_time):
        """计算每天的工作总秒数"""
        # 将time对象转换为秒数
        start_seconds = work_start_time.hour * 3600 + work_start_time.minute * 60 + work_start_time.second
        end_seconds = work_end_time.hour * 3600 + work_end_time.minute * 60 + work_end_time.second

        if end_seconds > start_seconds:
            return end_seconds - start_seconds
        else:
            # 跨天情况
            return (24 * 3600 - start_seconds) + end_seconds

    @staticmethod
    def calculate_salary_per_second(daily_salary, work_seconds_per_day):
        """计算每秒薪资"""
        return float(daily_salary) / work_seconds_per_day

    @staticmethod
    def calculate_current_day_seconds(work_start_time, current_time=None):
        """计算今天已工作的秒数"""
        if current_time is None:
            current_time = datetime.now()

        # 获取当前时间的 time 部分
        current_time_only = current_time.time()

        # 如果当前时间早于上班时间，返回0
        if current_time_only < work_start_time:
            return 0

        # 计算已工作秒数
        start_seconds = work_start_time.hour * 3600 + work_start_time.minute * 60 + work_start_time.second
        current_seconds = current_time_only.hour * 3600 + current_time_only.minute * 60 + current_time_only.second

        worked_seconds = current_seconds - start_seconds
        return max(0, worked_seconds)

    @staticmethod
    def calculate_realtime_salary(intern, current_time=None):
        """
        计算实时薪资（精确到秒）

        计算逻辑：
        1. 计算从入职到当前的总工作天数（不包括今天和请假天数）
        2. 计算今天已工作的秒数
        3. 实时薪资 = 完整工作天数 * 日薪 + 今天已工作秒数 * 每秒薪资
        """
        if current_time is None:
            current_time = datetime.now()

        # 每日固定工作秒数
        work_seconds_per_day = SalaryCalculator.calculate_work_seconds_per_day(
            intern.work_start_time,
            intern.work_end_time
        )

        # 每秒薪资
        salary_per_second = SalaryCalculator.calculate_salary_per_second(
            intern.daily_salary,
            work_seconds_per_day
        )

        # 计算从入职日期到今天的完整工作天数（不包括今天）
        entry_date = intern.entry_date
        today = current_time.date()

        if today <= entry_date:
            # 还未到入职日期
            return {
                'total_salary': 0.0,
                'completed_days': 0,
                'today_worked_seconds': 0,
                'today_salary': 0.0,
                'leave_days': 0,
                'leave_deduction': 0.0
            }

        # 总天数（不包括今天）
        total_days = (today - entry_date).days

        # 查询请假天数
        leave_count = LeaveRecord.query.filter(
            LeaveRecord.intern_id == intern.id,
            LeaveRecord.leave_date >= entry_date,
            LeaveRecord.leave_date < today  # 不包括今天
        ).count()

        # 实际工作天数 = 总天数 - 请假天数
        actual_work_days = total_days - leave_count

        # 已完成天数的薪资
        completed_days_salary = actual_work_days * float(intern.daily_salary)

        # 查询今天是否请假
        today_leave = LeaveRecord.query.filter(
            LeaveRecord.intern_id == intern.id,
            LeaveRecord.leave_date == today
        ).first()

        # 如果今天请假，则今天薪资为0
        if today_leave:
            today_worked_seconds = 0
            today_salary = 0.0
        else:
            # 计算今天已工作秒数
            today_worked_seconds = SalaryCalculator.calculate_current_day_seconds(
                intern.work_start_time,
                current_time
            )

            # 今天的薪资（不超过一天的薪资）
            today_salary = min(
                today_worked_seconds * salary_per_second,
                float(intern.daily_salary)
            )

        # 总薪资
        total_salary = completed_days_salary + today_salary

        return {
            'total_salary': round(total_salary, 2),
            'completed_days': actual_work_days,
            'today_worked_seconds': today_worked_seconds,
            'today_salary': round(today_salary, 2),
            'leave_days': leave_count,
            'leave_deduction': round(leave_count * float(intern.daily_salary), 2),
            'daily_salary': float(intern.daily_salary),
            'salary_per_second': round(salary_per_second, 6),
            'work_seconds_per_day': work_seconds_per_day
        }

    @staticmethod
    def calculate_monthly_salary(intern, year, month):
        """计算指定月份的薪资统计"""
        # 该月的第一天和最后一天
        first_day = date(year, month, 1)
        if month == 12:
            last_day = date(year + 1, 1, 1) - timedelta(days=1)
        else:
            last_day = date(year, month + 1, 1) - timedelta(days=1)

        # 考虑入职日期
        if intern.entry_date > last_day:
            # 该月还未入职
            return {
                'year': year,
                'month': month,
                'work_days': 0,
                'leave_days': 0,
                'total_salary': 0.0,
                'daily_salary': float(intern.daily_salary)
            }

        # 实际开始日期
        start_date = max(first_day, intern.entry_date)

        # 计算该月总天数
        total_days = (last_day - start_date).days + 1

        # 查询该月请假天数
        leave_days = LeaveRecord.query.filter(
            LeaveRecord.intern_id == intern.id,
            LeaveRecord.leave_date >= start_date,
            LeaveRecord.leave_date <= last_day
        ).count()

        # 实际工作天数
        work_days = total_days - leave_days

        # 月度薪资
        total_salary = work_days * float(intern.daily_salary)

        return {
            'year': year,
            'month': month,
            'work_days': work_days,
            'leave_days': leave_days,
            'total_salary': round(total_salary, 2),
            'daily_salary': float(intern.daily_salary),
            'total_days': total_days
        }

    @staticmethod
    def calculate_daily_progress(intern, target_date=None):
        """计算指定日期的每小时薪资进度"""
        if target_date is None:
            target_date = date.today()

        # 检查是否请假
        leave_record = LeaveRecord.query.filter(
            LeaveRecord.intern_id == intern.id,
            LeaveRecord.leave_date == target_date
        ).first()

        if leave_record:
            return {
                'date': target_date.strftime('%Y-%m-%d'),
                'is_leave': True,
                'hourly_progress': []
            }

        # 计算每小时的薪资进度
        work_seconds_per_day = SalaryCalculator.calculate_work_seconds_per_day(
            intern.work_start_time,
            intern.work_end_time
        )
        salary_per_second = SalaryCalculator.calculate_salary_per_second(
            intern.daily_salary,
            work_seconds_per_day
        )

        hourly_progress = []
        current_datetime = datetime.combine(target_date, intern.work_start_time)
        end_datetime = datetime.combine(target_date, intern.work_end_time)

        # 如果结束时间小于开始时间，说明跨天了
        if intern.work_end_time < intern.work_start_time:
            end_datetime += timedelta(days=1)

        accumulated_salary = 0.0
        hour_index = 0

        while current_datetime < end_datetime:
            # 计算到当前时刻的累计秒数
            seconds_from_start = (current_datetime - datetime.combine(target_date, intern.work_start_time)).total_seconds()
            accumulated_salary = seconds_from_start * salary_per_second

            hourly_progress.append({
                'hour': hour_index,
                'time': current_datetime.strftime('%H:%M:%S'),
                'accumulated_salary': round(accumulated_salary, 2)
            })

            current_datetime += timedelta(hours=1)
            hour_index += 1

        # 添加最后的结束时间点
        hourly_progress.append({
            'hour': hour_index,
            'time': end_datetime.strftime('%H:%M:%S'),
            'accumulated_salary': float(intern.daily_salary)
        })

        return {
            'date': target_date.strftime('%Y-%m-%d'),
            'is_leave': False,
            'hourly_progress': hourly_progress,
            'daily_salary': float(intern.daily_salary)
        }
