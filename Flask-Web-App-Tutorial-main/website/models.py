from . import db
from flask_login import UserMixin
from sqlalchemy.sql import func
from sqlalchemy import ForeignKey
from sqlalchemy import PrimaryKeyConstraint


class Note(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    data = db.Column(db.String(10000))
    date = db.Column(db.DateTime(timezone=True), default=func.now())
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))

class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    first_name = db.Column(db.String(150))
    last_name = db.Column(db.String(150))
    email = db.Column(db.String(150), unique=True)
    password = db.Column(db.String(150))
    position = db.Column(db.String(150))
    credential_level = db.Column(db.String(150))
    status = db.Column(db.String(150))


# personnel tables

class Personnel(db.Model):
    gps_id = db.Column(db.String(150), primary_key=True, unique=True)
    role = db.Column(db.String(150), nullable=False)
    is_stub = db.Column(db.Boolean, default=False)
    timestamp = db.Column(db.String(150))
    firstName = db.Column(db.String(150))
    middleName = db.Column(db.String(150))
    lastName = db.Column(db.String(150))
    sex = db.Column(db.String(150))
    age = db.Column(db.String(150))
    phone_main = db.Column(db.String(150))
    phone_other = db.Column(db.String(150))
    email = db.Column(db.String(150))
    tin = db.Column(db.String(150))
    region = db.Column(db.String(150))
    zone = db.Column(db.String(150))
    woreda = db.Column(db.String(150))
    city = db.Column(db.String(150))
    language = db.Column(db.String(10000))
    qualification = db.Column(db.String(150))
    position = db.Column(db.String(150))
    years_experience = db.Column(db.String(150))
    software_experience = db.Column(db.String(150))
    gps_experience = db.Column(db.String(150))
    gps_experience_project_years = db.Column(db.String(150))
    consultacy_experience = db.Column(db.String(150))
    research_area = db.Column(db.String(150))

    # Relationships
    supervisor_teams = db.relationship('Teams', backref='supervisor', lazy=True,
                                       foreign_keys='Teams.supervisor_id')
    enumerator_teams = db.relationship('Teams', backref='enumerator', lazy=True,
                                       foreign_keys='Teams.enumerator_id')
    project_users = db.relationship('Project_user', backref='supervisor_personnel', lazy=True,
                                    foreign_keys='Project_user.supervisor_id')

# quantitative_enumerators

class Qualitative_enumerators_deprecated(db.Model):
    __tablename__ = 'qualitative_enumerators_deprecated'
    # id = db.Column(db.Integer, primary_key=True)
    gps_id = db.Column(db.String(150), primary_key=True, unique=True)
    timestamp = db.Column(db.String(150))
    firstName = db.Column(db.String(150))
    middleName = db.Column(db.String(150))
    lastName = db.Column(db.String(150))
    sex = db.Column(db.String(150))
    age = db.Column(db.String(150))
    phone_main = db.Column(db.String(150))
    phone_other = db.Column(db.String(150))
    email = db.Column(db.String(150))
    tin = db.Column(db.String(150))
    region = db.Column(db.String(150))
    zone = db.Column(db.String(150))
    woreda = db.Column(db.String(150))
    city = db.Column(db.String(150))
    language = db.Column(db.String(10000))
    qualification = db.Column(db.String(150))
    position = db.Column(db.String(150))
    years_experience = db.Column(db.String(150))
    gps_experience = db.Column(db.String(150))
    gps_experience_project_years = db.Column(db.String(150))

class Quantitative_enumerators_deprecated(db.Model):
    __tablename__ = 'quantitative_enumerators_deprecated'
    # id = db.Column(db.Integer, primary_key=True)
    gps_id = db.Column(db.String(150), primary_key=True, unique=True)
    timestamp = db.Column(db.String(150))
    firstName = db.Column(db.String(150))
    middleName = db.Column(db.String(150))
    lastName = db.Column(db.String(150))
    sex = db.Column(db.String(150))
    age = db.Column(db.String(150))
    phone_main = db.Column(db.String(150))
    phone_other = db.Column(db.String(150))
    email = db.Column(db.String(150))
    tin = db.Column(db.String(150))
    region = db.Column(db.String(150))
    zone = db.Column(db.String(150))
    woreda = db.Column(db.String(150))
    city = db.Column(db.String(150))
    language = db.Column(db.String(10000))
    qualification = db.Column(db.String(150))
    position = db.Column(db.String(150))
    years_experience = db.Column(db.String(150))
    software_experience = db.Column(db.String(150))
    gps_experience = db.Column(db.String(150))
    gps_experience_project_years = db.Column(db.String(150))



class Supervisors_deprecated(db.Model):
    __tablename__ = 'supervisors_deprecated'
    # id = db.Column(db.Integer, primary_key=True)
    gps_id = db.Column(db.String(150), primary_key=True, unique=True)
    timestamp = db.Column(db.String(150))
    firstName = db.Column(db.String(150))
    middleName = db.Column(db.String(150))
    lastName = db.Column(db.String(150))
    sex = db.Column(db.String(150))
    age = db.Column(db.String(150))
    phone_main = db.Column(db.String(150))
    phone_other = db.Column(db.String(150))
    email = db.Column(db.String(150))
    tin = db.Column(db.String(150))
    region = db.Column(db.String(150))
    zone = db.Column(db.String(150))
    woreda = db.Column(db.String(150))
    city = db.Column(db.String(150))
    language = db.Column(db.String(10000))
    qualification = db.Column(db.String(150))
    position = db.Column(db.String(150))
    years_experience = db.Column(db.String(150))
    gps_experience = db.Column(db.String(150))
    gps_experience_project_years = db.Column(db.String(150))
    consultacy_experience = db.Column(db.String(150))
    research_area = db.Column(db.String(150))


class Coordinators_deprecated(db.Model):
    __tablename__ = 'coordinators_deprecated'
    # id = db.Column(db.Integer, primary_key=True)
    gps_id = db.Column(db.String(150), primary_key=True, unique=True)
    timestamp = db.Column(db.String(150))
    firstName = db.Column(db.String(150))
    middleName = db.Column(db.String(150))
    lastName = db.Column(db.String(150))
    sex = db.Column(db.String(150))
    age = db.Column(db.String(150))
    phone_main = db.Column(db.String(150))
    phone_other = db.Column(db.String(150))
    email = db.Column(db.String(150))
    tin = db.Column(db.String(150))
    region = db.Column(db.String(150))
    zone = db.Column(db.String(150))
    woreda = db.Column(db.String(150))
    city = db.Column(db.String(150))
    language = db.Column(db.String(10000))
    qualification = db.Column(db.String(150))
    position = db.Column(db.String(150))
    years_experience = db.Column(db.String(150))
    gps_experience = db.Column(db.String(150))
    gps_experience_project_years = db.Column(db.String(150))
    consultacy_experience = db.Column(db.String(150))
    research_area = db.Column(db.String(150))



class Enumerator_capi_training_evaluation(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    start = db.Column(db.String(150))
    project_id = db.Column(db.String(150))
    project_name = db.Column(db.String(150))
    project_start = db.Column(db.String(150))
    project_end = db.Column(db.String(150))
    super_id = db.Column(db.String(150))
    super_name = db.Column(db.String(150))
    enum_id = db.Column(db.String(150))
    enum_name = db.Column(db.String(150))
    enum_gender = db.Column(db.String(150))
    a1 = db.Column(db.String(150))
    a2 = db.Column(db.String(150))
    a3 = db.Column(db.String(150))
    a4 = db.Column(db.String(150))
    a5 = db.Column(db.String(150))
    total = db.Column(db.String(150))
    comment = db.Column(db.String(150))



class Enumerator_capi_field_evaluation(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    start = db.Column(db.String(150))
    project_id = db.Column(db.String(150))
    project_name = db.Column(db.String(150))
    project_start = db.Column(db.String(150))
    project_end = db.Column(db.String(150))
    super_id = db.Column(db.String(150))
    super_name = db.Column(db.String(150))
    enum_id = db.Column(db.String(150))
    enum_name = db.Column(db.String(150))
    enum_gender = db.Column(db.String(150))
    b1 = db.Column(db.String(150))
    b2 = db.Column(db.String(150))
    b3 = db.Column(db.String(150))
    b4 = db.Column(db.String(150))
    b5 = db.Column(db.String(150))
    b6 = db.Column(db.String(150))
    b7 = db.Column(db.String(150))
    total = db.Column(db.String(150))
    comment = db.Column(db.String(150))



class Enumerator_cati_training_evaluation(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    start = db.Column(db.String(150))
    project_id = db.Column(db.String(150))
    project_name = db.Column(db.String(150))
    project_start = db.Column(db.String(150))
    project_end = db.Column(db.String(150))
    super_id = db.Column(db.String(150))
    super_name = db.Column(db.String(150))
    enum_id = db.Column(db.String(150))
    enum_name = db.Column(db.String(150))
    enum_gender = db.Column(db.String(150))
    a1 = db.Column(db.String(150))
    a2 = db.Column(db.String(150))
    a3 = db.Column(db.String(150))
    a4 = db.Column(db.String(150))
    a5 = db.Column(db.String(150))
    total = db.Column(db.String(150))
    comment = db.Column(db.String(150))



class Enumerator_cati_field_evaluation(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    start = db.Column(db.String(150))
    project_id = db.Column(db.String(150))
    project_name = db.Column(db.String(150))
    project_start = db.Column(db.String(150))
    project_end = db.Column(db.String(150))
    super_id = db.Column(db.String(150))
    super_name = db.Column(db.String(150))
    enum_id = db.Column(db.String(150))
    enum_name = db.Column(db.String(150))
    enum_gender = db.Column(db.String(150))
    b1 = db.Column(db.String(150))
    b2 = db.Column(db.String(150))
    b3 = db.Column(db.String(150))
    b4 = db.Column(db.String(150))
    b5 = db.Column(db.String(150))
    b6 = db.Column(db.String(150))
    total = db.Column(db.String(150))
    comment = db.Column(db.String(150))


project_supervisors = db.Table('project_supervisors',
    db.Column('project_id', db.String(150), db.ForeignKey('projects.project_id'), primary_key=True),
    db.Column('supervisor_id', db.String(150), db.ForeignKey('personnel.gps_id'), primary_key=True)
)

project_enumerators = db.Table('project_enumerators',
    db.Column('project_id', db.String(150), db.ForeignKey('projects.project_id'), primary_key=True),
    db.Column('enumerator_id', db.String(150), db.ForeignKey('personnel.gps_id'), primary_key=True)
)

class Projects(db.Model):
    id = db.Column(db.Integer, unique=True)
    project_id = db.Column(db.String(150), primary_key=True)
    project_name = db.Column(db.String(150))
    project_type = db.Column(db.String(150))
    start_date = db.Column(db.String(150))
    end_date = db.Column(db.String(150))
    description = db.Column(db.String(150))
    # supervisors and enumerators string columns will be removed in the migration
    # but for now, they are mapped by the relationship
    project_status = db.Column(db.String(150))

    # Relationships
    teams = db.relationship('Teams', backref='project', lazy=True,
                            foreign_keys='Teams.project_id')
    project_users = db.relationship('Project_user', backref='project', lazy=True,
                                    foreign_keys='Project_user.project_id')
    supervisor_personnel = db.relationship('Personnel', secondary=project_supervisors, lazy='subquery',
        backref=db.backref('projects_supervised', lazy=True))
    enumerator_personnel = db.relationship('Personnel', secondary=project_enumerators, lazy='subquery',
        backref=db.backref('projects_enumerated', lazy=True))


class Teams(db.Model):
    __tablename__ = 'teams'

    id = db.Column(db.Integer, unique=True)
    project_id = db.Column(db.String(150), db.ForeignKey('projects.project_id'))
    supervisor_id = db.Column(db.String(150), db.ForeignKey('personnel.gps_id'))
    supervisor_name = db.Column(db.String(150))
    enumerator_id = db.Column(db.String(150), db.ForeignKey('personnel.gps_id'))
    enumerator_name = db.Column(db.String(150))
    region = db.Column(db.String(150))

    __table_args__ = (
        PrimaryKeyConstraint('project_id', 'supervisor_id', 'enumerator_id'),
    )


class Project_user(db.Model):
    __tablename__ = 'project_user'

    id = db.Column(db.Integer, unique=True)
    project_id = db.Column(db.String(150), db.ForeignKey('projects.project_id'))
    project_name = db.Column(db.String(150))
    supervisor_id = db.Column(db.String(150), db.ForeignKey('personnel.gps_id'))
    supervisor_name = db.Column(db.String(150))
    user_name = db.Column(db.String(150))
    password = db.Column(db.String(150))
    created_on = db.Column(db.DateTime(timezone=True), default=func.now())
    ex_date = db.Column(db.DateTime(timezone=True))
    status = db.Column(db.String(150))

    __table_args__ = (
        PrimaryKeyConstraint('project_id', 'supervisor_id'),
    )



    # PRIMARY KEY (project_id,supervisor_id,enumerator_id)
    # FOREIGN KEY (project_id) REFERENCES projects(project_id))")


# class Evaluation_enums(db.Model, UserMixin):
#     id = db.Column(db.Integer, primary_key=True)
#     start = db.Column(db.String(150))
#     project_id = db.Column(db.String(150))
#     project_name = db.Column(db.String(150))
#     project_period = db.Column(db.String(150))
#     super_name = db.Column(db.String(150))
#     enum_name = db.Column(db.String(150))
#     enum_id = db.Column(db.String(150))
#     super_id = db.Column(db.String(150))
#     eum_sex = db.Column(db.String(150))
#     note = db.Column(db.String(150))
#     a1 = db.Column(db.String(150))
#     a2 = db.Column(db.String(150))
#     a3 = db.Column(db.String(150))
#     a4 = db.Column(db.String(150))
#     a5 = db.Column(db.String(150))
#     training_total = db.Column(db.String(150))
#     b1 = db.Column(db.String(150))
#     b2 = db.Column(db.String(150))
#     b3 = db.Column(db.String(150))
#     b4 = db.Column(db.String(150))
#     b5 = db.Column(db.String(150))
#     b6 = db.Column(db.String(150))
#     b7 = db.Column(db.String(150))
#     field_total = db.Column(db.String(150))
#     total = db.Column(db.String(150))
#     coment = db.Column(db.String(150))
#     __version__ = db.Column(db.String(150))
#     _id = db.Column(db.String(150))
#     _uuid = db.Column(db.String(150))
#     _submission_time = db.Column(db.String(150))
#     _validation_status = db.Column(db.String(150))
#     _notes = db.Column(db.String(150))
#     _status = db.Column(db.String(150))
#     _submitted_by = db.Column(db.String(150))
#     _tags = db.Column(db.String(150))
#     _index = db.Column(db.String(150))
#     _notes_1 = db.Column(db.String(150))



# class Project(db.Model, UserMixin):
#     id = db.Column(db.Integer, primary_key=True)
#     project_id = db.Column(db.String(150), unique=True)
#     project_name = db.Column(db.String(150))
#     start_date = db.Column(db.String(150))
#     end_date = db.Column(db.String(150))
#     description = db.Column(db.String(150))
#     supervisors = db.Column(db.String(150))
#     enumerators = db.Column(db.String(150))
#     project_status = db.Column(db.String(150))




# class Teams(db.Model, UserMixin):
#     id = db.Column(db.Integer, primary_key=True)
#     project_id = db.Column(db.String(150))
#     supervisor_id = db.Column(db.String(150))
#     supervisor_name = db.Column(db.String(150))
#     enumerator_id = db.Column(db.String(150))
#     enumerator_name = db.Column(db.String(150))
#     region = db.Column(db.String(150))