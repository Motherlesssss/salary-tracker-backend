from app import db
from datetime import datetime

class Intern(db.Model):
    """实习生模型"""
    __tablename__ = 'interns'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), nullable=False)
    employee_id = db.Column(db.String(20), unique=True, nullable=False)
    daily_salary = db.Column(db.Numeric(10, 2), nullable=False)  # 每日固定薪资
    work_start_time = db.Column(db.Time, nullable=False)  # 上班时间 如 09:00:00
    work_end_time = db.Column(db.Time, nullable=False)  # 下班时间 如 18:00:00
    phone = db.Column(db.String(20))
    department = db.Column(db.String(50))
    entry_date = db.Column(db.Date, nullable=False)  # 入职日期
    status = db.Column(db.String(20), default='active')  # active/inactive
    created_at = db.Column(db.DateTime, default=datetime.now)
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)

    # 关系
    leave_records = db.relationship('LeaveRecord', backref='intern', lazy='dynamic', cascade='all, delete-orphan')

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'employee_id': self.employee_id,
            'daily_salary': float(self.daily_salary),
            'work_start_time': self.work_start_time.strftime('%H:%M:%S') if self.work_start_time else None,
            'work_end_time': self.work_end_time.strftime('%H:%M:%S') if self.work_end_time else None,
            'phone': self.phone,
            'department': self.department,
            'entry_date': self.entry_date.strftime('%Y-%m-%d') if self.entry_date else None,
            'status': self.status,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else None
        }


class LeaveRecord(db.Model):
    """请假记录模型"""
    __tablename__ = 'leave_records'

    id = db.Column(db.Integer, primary_key=True)
    intern_id = db.Column(db.Integer, db.ForeignKey('interns.id'), nullable=False)
    leave_date = db.Column(db.Date, nullable=False)  # 请假日期
    reason = db.Column(db.Text)  # 请假原因
    created_at = db.Column(db.DateTime, default=datetime.now)

    __table_args__ = (
        db.UniqueConstraint('intern_id', 'leave_date', name='uq_intern_leave_date'),
    )

    def to_dict(self):
        return {
            'id': self.id,
            'intern_id': self.intern_id,
            'leave_date': self.leave_date.strftime('%Y-%m-%d') if self.leave_date else None,
            'reason': self.reason,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else None
        }
