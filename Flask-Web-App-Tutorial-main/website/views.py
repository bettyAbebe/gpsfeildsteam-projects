from flask import Blueprint, render_template, request, flash, jsonify, send_file, make_response
from flask_login import login_required, current_user
from flask import session
from .models import Note, User, Personnel, Projects, Teams,Enumerator_capi_training_evaluation,Enumerator_capi_field_evaluation,Enumerator_cati_training_evaluation,Enumerator_cati_field_evaluation
from . import db
import json
import numpy as np
import pandas as pd
import io
import csv
from sqlalchemy.orm import aliased
from sqlalchemy.sql import func
import zipfile
from datetime import date






views = Blueprint('views', __name__)



def get_with_lan(data):
    lan = ['Afan Oromo','Afarigna','Agnwak','Amharic','Gamao','Guragenga','Hadiya','Nuer','Sidamigna','Somaligna','Tigrigna','Wolayta']
    numbers = list(range(0, 12))
    df_out  = pd.DataFrame()
    for i in range(len(lan)):
        df_out = data[data['language'].str.contains(lan[i], na=False)]
        numbers[i] = len(df_out)

    return numbers

def add_qln(ql,qn):

    numbers = list(range(0, 12))
    for i in range(len(ql)):
        numbers[i]= ql[i]+qn[i]

    return numbers

def get_with_reg(data):
    reg = ['Addis Ababa','Afar','Amhara','Benishangul-Gumuz','Dire Dawa','Gambella','Harari','Oromia','Sidama','SNNPR','Somali','Tigray']
    numbers = list(range(0, 12))
    df_out  = pd.DataFrame()
    for i in range(len(reg)):
        df_out = data[data['region'].str.contains(reg[i], na=False)]
        numbers[i] = len(df_out)



    return numbers

def add_rln(ql,qn):


    numbers = list(range(0, 12))
    for i in range(len(ql)):
        numbers[i]= ql[i]+qn[i]

    return numbers

#     # Filter records where 'language' contains the substring `lan_input`
#         Personnel.language.ilike(f'%{lan_input}%')
#     ).all()

def get_intersection_(data1,data2,model1,model2):


    quali_values = {record.some_column for record in data1}
    quant_values = {record.some_column for record in data2}

    intersection = quali_values.intersection(quant_values)

    intersected_quali_records = model1.query.filter(
        model2.some_column.in_(intersection)
    ).all()

    return intersected_quali_records

def get_intersection(data1,data2,model1):


    if len(data1)>0 and len(data2)==0:
        out = data1
    elif len(data2)>0 and len(data1)==0:
        out = data2
    else:
        # Extract the 'name' values from qnbach and qmas
        qnbach_names = {item.gps_id for item in data1}
        qmas_names = {item.gps_id for item in data2}

        # Find the intersection
        intersection_names = qnbach_names & qmas_names

        # If you want to get the full objects from qnbach that have matching names
        intersection_qnbach = [item for item in data1 if item.gps_id in intersection_names]

        out = intersection_qnbach

    return out

def get_union(data1,data2,model1):


    if len(data1)>0 and len(data2)==0:
        out = data1
    elif len(data2)>0 and len(data1)==0:
        out = data2
    else:

        # Extract the 'gps_id' values from qnbach and qmas
        qnbach_gps_ids = {item.gps_id for item in data1}
        qmas_gps_ids = {item.gps_id for item in data2}

        # Get the union of qnbach_gps_ids and qmas_gps_ids
        union_gps_ids = qnbach_gps_ids.union(qmas_gps_ids)

        # Query to get all instances with the gps_id in the union set
        # Fetch records from Personnel based on the union_gps_ids
        union_qmas = model1.query.filter(model1.gps_id.in_(union_gps_ids)).all()

        # Output or use the union_qmas list as needed
        out = union_qmas

    return out

def get_by_region(reg_input, model, role=None):
    # Filter records where 'language' contains the substring `lan_input`
    
    reg = ['Addis Ababa','Afar','Amhara','Benishangul-Gumuz','Dire Dawa','Gambella','Harari','Oromia','Sidama','SNNPR','Somali','Tigray']
    df_out  = pd.DataFrame()
    if reg_input!="all":
        out = model.query.filter_by(role=role).filter(
        model.region.ilike(f'%{reg[int(reg_input)-1]}%')
        ).all()
    else:
        if role:
            out = model.query.filter_by(role=role).all()
        else:
            out = model.query.all()

    return out


def get_byRegion(region,df):
    reg = ['Addis Ababa','Afar','Amhara','Benishangul-Gumuz','Dire Dawa','Gambella','Harari','Oromia','Sidama','SNNPR','Somali','Tigray']
    df_out  = pd.DataFrame()
    if region!="all":
        df_out = df[df['region'].str.contains(reg[int(region, na=False)-1])]
    else:
        df_out = df

    return df_out

def get_by_lang(lan_input,model):
    # Filter records where 'language' contains the substring `lan_input`
    out = model.query.filter(
        model.language.ilike(f'%{lan_input}%')
    ).all()
    return out

def get_byLang(lan_input,df_byRegion):
    
    df_out  = pd.DataFrame()
    df_out = df_byRegion[df_byRegion['language'].str.contains(lan_input, na=False)]

    return df_out


def get_byProject(df,df_eval,project):
    
    df_out  = pd.DataFrame()
    if project=='all':
        df_out = df
    elif project=='all_p':
        df_out = pd.merge(df, df_eval, left_on='gps_id', right_on='enum_id')
    else:
        df_eval = df_eval[df_eval['project_id'].str.contains(project, na=False)]
        df_out = pd.merge(df, df_eval, left_on='gps_id', right_on='enum_id')

    return df_out

def get_by_gender(gen_input,model):
    # Filter records where 'language' contains the substring `lan_input`


    
    if gen_input=='all':
        if role:
            out = model.query.filter_by(role=role).all()
        else:
            out = model.query.all()
    else:
        out = model.query.filter(
        model.sex.ilike(f'%{gen_input}%')
        ).all()

    return out

def get_byGenger(gender,df):
    
    gender = str(gender)
    df_out  = pd.DataFrame()
    if gender=='all':
        df_out = df
    else:
        df_out = df[df['sex'].str.contains(gender, na=False)]

    return df_out


def drop_dup(column1, column2, data):
    # Query to get unique combinations of column1 and column2
    subquery = (
        db.session.query(
            data.column1,
            data.column2
        )
        .distinct()
        .subquery()
    )

    # Join with the original table to get the full rows based on unique column1 and column2 combinations
    unique_rows = db.session.query(data).join(subquery,
        (data.column1 == subquery.c.column1) &
        (data.column2 == subquery.c.column2)
    ).all()

    # Convert result to a list of dictionaries or other desired format
    result = [{'id': row.id, 'project_id': row.column1, 'enumerator_id': row.column2} for row in unique_rows]

    return unique_rows


def get_name_super(data,gps_id):
    n = len(gps_id)

    name_array = np.empty(n, dtype='U100')

    for i in range(len(gps_id)):
        supervisor = Personnel.query.filter_by(role='supervisor').filter_by(gps_id=gps_id[i]).first()
        if supervisor:
            name_array[i] = supervisor.firstName+' '+supervisor.middleName+' '+supervisor.lastName
        else:
            name_array[i] = "No Supervisor"  # If no supervisor found

    return name_array

def get_name(data_all,gps_id):
    n = len(gps_id)

    name_array = np.empty(n, dtype='U100')

    for i in range(len(gps_id)):
        data = data_all.query.filter_by(gps_id=gps_id[i]).first()
        if data:
            name_array[i] = data.firstName+' '+data.middleName+' '+data.lastName
        else:
            name_array[i] = "No Enumerators"  # If no supervisor found

    return name_array


def get_name_both(data_qual,date_quant,gps_id):

    n = len(gps_id)

    name_array = np.empty(n, dtype='U100')

    for i in range(len(gps_id)):

        if gps_id[i].startswith('EL'):

            data = data_qual.query.filter_by(gps_id=gps_id[i]).first()
            if data:
                name_array[i] = data.firstName+' '+data.middleName+' '+data.lastName
            else:
                name_array[i] = "No Enumerators"  # If no supervisor found

        elif gps_id[i].startswith('EN'):

            data = date_quant.query.filter_by(gps_id=gps_id[i]).first()
            if data:
                name_array[i] = data.firstName+' '+data.middleName+' '+data.lastName
            else:
                name_array[i] = "No Enumerators"  # If no supervisor found
        else:
            print(f"The {i}th element '{gps_id[i]}' does not start with 'EN' or 'EL'.")


    return name_array




def get_list(data):


    result = data.split(",")
    id_array = np.empty(len(result), dtype='U100')
    for i in range(len(result)):

        one = result[i].replace("'", "")
        two = one.replace("[", "")
        three = two.replace("]", "")
        four = three.replace(" ", "")
        id_array[i]= four


    return id_array


def proper_list(data):

    if ',' not in str(data):
        formatted_data = data
    else:
        data = str(data)

        # Convert the string to a proper list using ast.literal_eval
        # First, add commas between items to match list syntax
        formatted_data = data.replace("'", "").replace("[", "").replace("]", "").split()

        # Now, it's a proper list
        print(formatted_data)


        return formatted_data





@views.route('/', methods=['GET', 'POST'])
@login_required
def home():



    all_users = User.query.all()
    all_quali = Personnel.query.filter_by(role='qualitative_enumerator').all()
    all_quant = Personnel.query.filter_by(role='quantitative_enumerator').all()
    all_super = Personnel.query.filter_by(role='supervisor').all()
    all_coord = Personnel.query.filter_by(role='coordinator').all()
    all_proj = Projects.query.all()
    all_team = Teams.query.all()
    projects = Projects.query.all()
    teams = Teams.query.all()

    # Convert SQLAlchemy query results to pandas DataFrames
    df_users = pd.DataFrame([vars(user) for user in all_users])
    df_quali = pd.DataFrame([vars(q) for q in all_quali])
    df_quant = pd.DataFrame([vars(q) for q in all_quant])
    df_super = pd.DataFrame([vars(s) for s in all_super])
    df_coord = pd.DataFrame([vars(c) for c in all_coord])
    df_proj = pd.DataFrame([{**vars(p), 'supervisors': ','.join([s.gps_id for s in p.supervisor_personnel]), 'enumerators': ','.join([e.gps_id for e in p.enumerator_personnel])} for p in all_proj])
    df_team = pd.DataFrame([vars(t) for t in all_team])

    lqenums = get_with_lan(df_quali)
    lqnenums = get_with_lan(df_quant)
    lsupers = get_with_lan(df_super)
    lcoors = get_with_lan(df_coord)
    lenums = add_qln(lqenums,lqnenums)

    rqenums = get_with_reg(df_quali)
    rqnenums = get_with_reg(df_quant)
    rsupers = get_with_reg(df_super)
    rcoors = get_with_reg(df_coord)
    renums = add_rln(rqenums,rqnenums)
    data = renums

    qbach = Personnel.query.filter_by(role='qualitative_enumerator').filter_by(qualification='BA or BSC').all()
    qnbach = Personnel.query.filter_by(role='quantitative_enumerator').filter_by(qualification='BA or BSC').all()
    sbach = Personnel.query.filter_by(role='supervisor').filter_by(qualification='BA or BSC').all()
    cbach = Personnel.query.filter_by(role='coordinator').filter_by(qualification='BA or BSC').all()

    qmas = Personnel.query.filter_by(role='qualitative_enumerator').filter_by(qualification='MA or MSC').all()
    qnmas = Personnel.query.filter_by(role='quantitative_enumerator').filter_by(qualification='MA or MSC').all()
    smas = Personnel.query.filter_by(role='supervisor').filter_by(qualification='MA or MSC').all()
    cmas = Personnel.query.filter_by(role='coordinator').filter_by(qualification='MA or MSC').all()

    ebachp = int(((len(qbach)+len(qnbach))/(len(all_quali)+len(all_quant)))*100)
    sbachp = int((len(sbach)/len(all_super))*100)
    cbachp = int((len(cbach)/len(all_coord))*100)

    emasp = int(((len(qmas)+len(qnmas))/(len(all_quali)+len(all_quant)))*100)
    smasp = int((len(smas)/len(all_super))*100)
    cmasp = int((len(cmas)/len(all_coord))*100)



    if request.method == 'POST': 


        all_users = User.query.all()
        all_quali = Personnel.query.filter_by(role='qualitative_enumerator').all()
        all_quant = Personnel.query.filter_by(role='quantitative_enumerator').all()
        all_super = Personnel.query.filter_by(role='supervisor').all()
        all_coord = Personnel.query.filter_by(role='coordinator').all()



        #     flash('Note is too short!', category='error') 
        #     flash('Note added!', category='success')

    return render_template("home.html", user=current_user, qenums = all_quali, qtenums = all_quant, supe = all_super, coor = all_coord,
                           lqenums = lqenums, lqnenums=lqnenums, lsupers=lsupers, lcoors=lcoors, lenums=lenums, rqenums = rqenums, 
                           rqnenums=rqnenums, rsupers=rsupers, rcoors=rcoors, renums=renums,data=data,all_proj=all_proj,projects=projects,
                           teams=teams,ebachp=ebachp,sbachp=sbachp,cbachp=cbachp,emasp=emasp,smasp=smasp,cmasp=cmasp)



@views.route('/delete-note', methods=['POST'])
def delete_note():  
    note = json.loads(request.data) # this function expects a JSON from the INDEX.js file 
    noteId = note['noteId']
    note = Note.query.get(noteId)

    return jsonify({})


# @views.route('/enums_r', methods=['POST'])
#     global data





@views.route('/register', methods=['GET', 'POST'])
@login_required
def register():

    return render_template("sign_up.html", user=current_user)


@views.route('/enumerators', methods=['GET', 'POST'])
@login_required
def enumerators():
    
    all_users = User.query.all()
    all_quali = Personnel.query.filter_by(role='qualitative_enumerator').all()
    all_quant = Personnel.query.filter_by(role='quantitative_enumerator').all()
    all_super = Personnel.query.filter_by(role='supervisor').all()
    all_coord = Personnel.query.filter_by(role='coordinator').all()
    all_proj = Projects.query.all()
    all_team = Teams.query.all()
    projects = Projects.query.all()
    teams = Teams.query.all()
    t_eval = Enumerator_capi_training_evaluation.query.all()
    f_eval = Enumerator_capi_field_evaluation.query.all()
    out = all_quant

    # Convert SQLAlchemy query results to pandas DataFrames
    df_users = pd.DataFrame([vars(user) for user in all_users])
    df_quali = pd.DataFrame([vars(q) for q in all_quali])
    df_quant = pd.DataFrame([vars(q) for q in all_quant])
    df_super = pd.DataFrame([vars(s) for s in all_super])
    df_coord = pd.DataFrame([vars(c) for c in all_coord])
    df_proj = pd.DataFrame([{**vars(p), 'supervisors': ','.join([s.gps_id for s in p.supervisor_personnel]), 'enumerators': ','.join([e.gps_id for e in p.enumerator_personnel])} for p in all_proj])
    df_team = pd.DataFrame([vars(t) for t in all_team])
    df_teval = pd.DataFrame([vars(t) for t in t_eval])
    df_feval = pd.DataFrame([vars(t) for t in f_eval])

    qbach = Personnel.query.filter_by(role='qualitative_enumerator').filter_by(qualification='BA or BSC').all()
    qnbach = Personnel.query.filter_by(role='quantitative_enumerator').filter_by(qualification='BA or BSC').all()
    qmas = Personnel.query.filter_by(role='qualitative_enumerator').filter_by(qualification='MA or MSC').all()
    qnmas = Personnel.query.filter_by(role='quantitative_enumerator').filter_by(qualification='MA or MSC').all()

    qbachp = int((len(qbach)/len(all_quali))*100)
    qnbachp = int((len(qnbach)/len(all_quant))*100)

    qmasp = int((len(qmas)/len(all_quali))*100)
    qnmasp = int((len(qnmas)/len(all_quant))*100)

    rqenums = get_with_reg(df_quali)
    rqnenums = get_with_reg(df_quant)

    #New
    # t_eval 
    # Query to get unique combinations of column1 and column2
    subquery = (
        db.session.query(
            Teams.project_id,
            Teams.enumerator_id
        )
        .distinct()
        .subquery()
    )

    # Join with the original table to get the full rows based on unique column1 and column2 combinations
    unique_rows = db.session.query(Teams).join(subquery,
        (Teams.project_id == subquery.c.project_id) &
        (Teams.enumerator_id == subquery.c.enumerator_id)
    ).all()
    
    team_unique = unique_rows

    #New
    # t_eval 
    # Query to get unique combinations of column1 and column2
    subquery_eval = (
        db.session.query(
            Enumerator_capi_training_evaluation.project_id,
            Enumerator_capi_training_evaluation.enum_id
        )
        .distinct()
        .subquery()
    )

    # Join with the original table to get the full rows based on unique column1 and column2 combinations
    unique_rows_eval = db.session.query(Enumerator_capi_training_evaluation).join(subquery_eval,
        (Enumerator_capi_training_evaluation.project_id == subquery_eval.c.project_id) &
        (Enumerator_capi_training_evaluation.enum_id == subquery_eval.c.enum_id)
    ).all()
    
    tEval_unique = unique_rows_eval

    # f_eval 
    # Query to get unique combinations of column1 and column2
    subquery_feval = (
        db.session.query(
            Enumerator_capi_field_evaluation.project_id,
            Enumerator_capi_field_evaluation.enum_id
        )
        .distinct()
        .subquery()
    )

    # Join with the original table to get the full rows based on unique column1 and column2 combinations
    unique_rows_feval = db.session.query(Enumerator_capi_field_evaluation).join(subquery_feval,
        (Enumerator_capi_field_evaluation.project_id == subquery_feval.c.project_id) &
        (Enumerator_capi_field_evaluation.enum_id == subquery_feval.c.enum_id)
    ).all()
    
    fEval_unique = unique_rows_feval


    if request.method == 'POST':
        if request.form.get("search"):
            

            download_id = ''
            # 1. Filter by position
            position = request.form.get('position')
            download_id = download_id + str(position)
            if position =="2":
                df = df_quali
            else:
                df = df_quant
            

            #New
            if position =="2":
                model = Personnel
                role = 'qualitative_enumerator'
            else:
                model = Personnel
                role = 'quantitative_enumerator'
            if role:
                out = model.query.filter_by(role=role).all()
            else:
                out = model.query.all()

            # 2. Get by Region 
            region = request.form.get('region')
            df_out = get_byRegion(region,df)

            #New
            out_reg = get_by_region(region, model, role)
            out_lang = out_reg

            # 3. Get by Language 
            lang = False
            lan = ['gridCheck1','gridCheck2','gridCheck3','gridCheck4','gridCheck5','gridCheck6','gridCheck7','gridCheck8','gridCheck9','gridCheck10','gridCheck11','gridCheck12','gridCheck13']
            lang_all = request.form.get('choice')
            if lang_all:

                for x in range(12):
                    if len(request.form.getlist(lan[x]))>0:
                        lan_input = request.form.get(lan[x])

                        df_out = get_byLang(lan_input,df_out)
                        #New
                        if x>1:
                            out_lang_ = get_by_lang(lan_input,model)
                            out = get_intersection(out,out_lang_,model)
                        else:
                            out = get_by_lang(lan_input,model)
                        
                        out_lang = out
                        lang = True

            else:

                for x in range(12):

                    if len(request.form.getlist(lan[x]))>0:
                        lan_input = request.form.get(lan[x])
                        df_out = get_byLang(lan_input,df_out)
                        #New
                        if x>1:
                            out_lang_ = get_by_lang(lan_input,model)
                            out = get_union(out,out_lang_,model)
                        else:
                            out = get_by_lang(lan_input,model)
                        
                        out_lang = out
                        lang = True

            #2nd intersection
            if lang == True:
                out = get_intersection(out_reg,out_lang,model)
            else:
                out = out_reg

            # 4. Get by Gender 
            gender = request.form.get('gender_enums')
            df_out = get_byGenger(gender,df_out)

            #New 
            out_gen = get_by_gender(gender,model)
            out = get_intersection(out,out_gen,model)

            df_team = df_team.drop_duplicates(
                subset = ['project_id', 'enumerator_id'], keep='first' ).reset_index(drop = True)
            
            df_eval = df_teval.drop_duplicates(
                subset = ['project_id', 'enum_id'], keep='first' ).reset_index(drop = True)
            
            #New
            # t_eval 
            # Query to get unique combinations of column1 and column2
            subquery = (
                db.session.query(
                    Teams.project_id,
                    Teams.enumerator_id
                )
                .distinct()
                .subquery()
            )

            # Join with the original table to get the full rows based on unique column1 and column2 combinations
            unique_rows = db.session.query(Teams).join(subquery,
                (Teams.project_id == subquery.c.project_id) &
                (Teams.enumerator_id == subquery.c.enumerator_id)
            ).all()
            
            team_unique = unique_rows

            #New
            # t_eval 
            # Query to get unique combinations of column1 and column2
            subquery_eval = (
                db.session.query(
                    Enumerator_capi_training_evaluation.project_id,
                    Enumerator_capi_training_evaluation.enum_id
                )
                .distinct()
                .subquery()
            )

            # Join with the original table to get the full rows based on unique column1 and column2 combinations
            unique_rows_eval = db.session.query(Enumerator_capi_training_evaluation).join(subquery_eval,
                (Enumerator_capi_training_evaluation.project_id == subquery_eval.c.project_id) &
                (Enumerator_capi_training_evaluation.enum_id == subquery_eval.c.enum_id)
            ).all()
            
            tEval_unique = unique_rows_eval

            # f_eval 
            # Query to get unique combinations of column1 and column2
            subquery_feval = (
                db.session.query(
                    Enumerator_capi_field_evaluation.project_id,
                    Enumerator_capi_field_evaluation.enum_id
                )
                .distinct()
                .subquery()
            )

            # Join with the original table to get the full rows based on unique column1 and column2 combinations
            unique_rows_feval = db.session.query(Enumerator_capi_field_evaluation).join(subquery_feval,
                (Enumerator_capi_field_evaluation.project_id == subquery_feval.c.project_id) &
                (Enumerator_capi_field_evaluation.enum_id == subquery_feval.c.enum_id)
            ).all()
            
            fEval_unique = unique_rows_feval


            # 5. Get by Project 
            project = request.form.get('project')
            df_out = get_byProject(df_out,df_eval,project)

            #Length 
            len_df = len(df_out)
            df_id = df_out[['gps_id']].to_numpy()
            df_pid = df_proj[['project_id']].to_numpy()
            

            
            #     df_out.to_excel(writer) 


            return render_template("enumerators_search.html", user=current_user,all_qual=all_quali,all_quant=all_quant, rqenums = rqenums, rqnenums=rqnenums,
                        qbachp=qbachp,qnbachp=qnbachp,qmasp=qmasp,qnmasp=qnmasp,projects=projects,teams=teams,df_proj=df_proj,df_out=df_out,len_df=len_df,
                        df_id=df_id,df_pid=df_pid,df_eval=df_eval,out=out,team_unique=team_unique,tEval_unique=tEval_unique,fEval_unique=fEval_unique,
                        position=position,region=region,lang_all=lang_all,gender=gender,project=project)

############################################################################################################################################
        elif request.form.get("download_searched_enums"):

            
            print('________________________HERE_HERE_HERE____________________________')
            print()
            print('__________________________________________________________________')
            download_id = ''
            # 1. Filter by position
            position = request.form.get('position')
            download_id = download_id + str(position)
            if position =="2":
                df = df_quali
            else:
                df = df_quant
            

            #New
            if position =="2":
                model = Personnel
                role = 'qualitative_enumerator'
            else:
                model = Personnel
                role = 'quantitative_enumerator'
            if role:
                out = model.query.filter_by(role=role).all()
            else:
                out = model.query.all()

            # 2. Get by Region 
            region = request.form.get('region')
            df_out = get_byRegion(region,df)

            #New
            out_reg = get_by_region(region, model, role)
            out_lang = out_reg

            # 3. Get by Language 
            lang = False
            lan = ['gridCheck1','gridCheck2','gridCheck3','gridCheck4','gridCheck5','gridCheck6','gridCheck7','gridCheck8','gridCheck9','gridCheck10','gridCheck11','gridCheck12','gridCheck13']
            lang_all = request.form.get('choice')
            if lang_all:

                for x in range(12):
                    if len(request.form.getlist(lan[x]))>0:
                        lan_input = request.form.get(lan[x])

                        df_out = get_byLang(lan_input,df_out)
                        #New
                        if x>1:
                            out_lang_ = get_by_lang(lan_input,model)
                            out = get_intersection(out,out_lang_,model)
                        else:
                            out = get_by_lang(lan_input,model)
                        
                        out_lang = out
                        lang = True

            else:

                for x in range(12):

                    if len(request.form.getlist(lan[x]))>0:
                        lan_input = request.form.get(lan[x])
                        df_out = get_byLang(lan_input,df_out)
                        #New
                        if x>1:
                            out_lang_ = get_by_lang(lan_input,model)
                            out = get_union(out,out_lang_,model)
                        else:
                            out = get_by_lang(lan_input,model)
                        
                        out_lang = out
                        lang = True

            #2nd intersection
            if lang == True:
                out = get_intersection(out_reg,out_lang,model)
            else:
                out = out_reg

            # 4. Get by Gender 
            gender = request.form.get('gender_enums')
            df_out = get_byGenger(gender,df_out)

            #New 
            out_gen = get_by_gender(gender,model)
            out = get_intersection(out,out_gen,model)

            df_team = df_team.drop_duplicates(
                subset = ['project_id', 'enumerator_id'], keep='first' ).reset_index(drop = True)
            
            df_eval = df_teval.drop_duplicates(
                subset = ['project_id', 'enum_id'], keep='first' ).reset_index(drop = True)




            # 5. Get by Project 
            project = request.form.get('project')
            df_out = get_byProject(df_out,df_eval,project)

            #Length 
            len_df = len(df_out)
            df_id = df_out[['gps_id']].to_numpy()
            df_pid = df_proj[['project_id']].to_numpy()




            # Fetch the data from your database
            team_field = out
            
            # Convert data to lists of dictionaries
            team_field_data = [f.__dict__ for f in team_field]

            # Create dataframes
            df_field = pd.DataFrame(team_field_data)

            # Drop SQLAlchemy metadata
            df_field = df_field.drop(columns=['_sa_instance_state'], errors='ignore')

            # Ensure column order
            df_field = df_field[sorted(df_field.columns)]  # Sort columns alphabetically, adjust as needed

            # Create in-memory CSV files
            csv_training = io.BytesIO()
            csv_field = io.BytesIO()

            # Write dataframes to CSV
            df_field.to_csv(csv_field, index=False, encoding='utf-8')

            # Ensure to seek to the beginning of each BytesIO object
            csv_field.seek(0)

            # Create a ZIP file in memory
            zip_buffer = io.BytesIO()
            with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
                # Add CSV files to the ZIP file
                zip_file.writestr('Enumerators.csv', csv_field.getvalue())

            # Seek to the beginning of the ZIP file
            zip_buffer.seek(0)

            # Create a response object and set its content type and disposition
            response = make_response(zip_buffer.getvalue())
            response.headers["Content-Disposition"] = "attachment; filename=Enumerators.zip"
            response.headers["Content-type"] = "application/zip"

            return response


############################################################################################################################################
    lqenums = get_with_lan(df_quali)
    lqnenums = get_with_lan(df_quant)
    lenums = add_qln(lqenums,lqnenums)

    return render_template("enumerators.html", user=current_user,all_qual=all_quali,all_quant=all_quant, rqenums = rqenums, rqnenums=rqnenums,
                           qbachp=qbachp,qnbachp=qnbachp,qmasp=qmasp,qnmasp=qnmasp,projects=projects,teams=teams,df_proj=df_proj,tEval_unique=tEval_unique,
                           fEval_unique=fEval_unique, lenums=lenums)





@views.route('/download_all', methods=['POST'])
def download_all():
    # Fetch the data from your database
    team_training = Personnel.query.filter_by(role='qualitative_enumerator').all()
    team_field = Personnel.query.filter_by(role='quantitative_enumerator').all()
    
    # Convert data to lists of dictionaries
    team_training_data = [t.__dict__ for t in team_training]
    team_field_data = [f.__dict__ for f in team_field]

    # Create dataframes
    df_training = pd.DataFrame(team_training_data)
    df_field = pd.DataFrame(team_field_data)

    # Drop SQLAlchemy metadata
    df_training = df_training.drop(columns=['_sa_instance_state'], errors='ignore')
    df_field = df_field.drop(columns=['_sa_instance_state'], errors='ignore')

    # Ensure column order
    df_training = df_training[sorted(df_training.columns)]  # Sort columns alphabetically, adjust as needed
    df_field = df_field[sorted(df_field.columns)]  # Sort columns alphabetically, adjust as needed

    # Create in-memory CSV files
    csv_training = io.BytesIO()
    csv_field = io.BytesIO()

    # Write dataframes to CSV
    df_training.to_csv(csv_training, index=False, encoding='utf-8')
    df_field.to_csv(csv_field, index=False, encoding='utf-8')

    # Ensure to seek to the beginning of each BytesIO object
    csv_training.seek(0)
    csv_field.seek(0)

    # Create a ZIP file in memory
    zip_buffer = io.BytesIO()
    with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
        # Add CSV files to the ZIP file
        zip_file.writestr('Qualitative.csv', csv_training.getvalue())
        zip_file.writestr('Quantitative.csv', csv_field.getvalue())

    # Seek to the beginning of the ZIP file
    zip_buffer.seek(0)

    # Create a response object and set its content type and disposition
    response = make_response(zip_buffer.getvalue())
    response.headers["Content-Disposition"] = "attachment; filename=Enumerators.zip"
    response.headers["Content-type"] = "application/zip"

    return response


@views.route('/download_searched_enums', methods=['POST'])
def download_searched_enums():



    print('+++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++')
    print('+++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++')
    print('+++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++')

    all_users = User.query.all()
    all_quali = Personnel.query.filter_by(role='qualitative_enumerator').all()
    all_quant = Personnel.query.filter_by(role='quantitative_enumerator').all()
    all_super = Personnel.query.filter_by(role='supervisor').all()
    all_coord = Personnel.query.filter_by(role='coordinator').all()
    all_proj = Projects.query.all()
    all_team = Teams.query.all()
    projects = Projects.query.all()
    teams = Teams.query.all()
    t_eval = Enumerator_capi_training_evaluation.query.all()
    f_eval = Enumerator_capi_field_evaluation.query.all()

    df_users = pd.DataFrame([vars(user) for user in all_users])
    df_quali = pd.DataFrame([vars(q) for q in all_quali])
    df_quant = pd.DataFrame([vars(q) for q in all_quant])
    df_super = pd.DataFrame([vars(s) for s in all_super])
    df_coord = pd.DataFrame([vars(c) for c in all_coord])
    df_proj = pd.DataFrame([{**vars(p), 'supervisors': ','.join([s.gps_id for s in p.supervisor_personnel]), 'enumerators': ','.join([e.gps_id for e in p.enumerator_personnel])} for p in all_proj])
    df_team = pd.DataFrame([vars(t) for t in all_team])
    df_teval = pd.DataFrame([vars(t) for t in t_eval])
    df_feval = pd.DataFrame([vars(t) for t in f_eval])


    download_id = ''
    # 1. Filter by position
    position = request.form.get('position')
    download_id = download_id + str(position)
    if position =="2":
        df = df_quali
    else:
        df = df_quant
    

    #New
    if position =="2":
        model = Personnel
        role = 'qualitative_enumerator'
    else:
        model = Personnel
        role = 'quantitative_enumerator'
    if role:
        out = model.query.filter_by(role=role).all()
    else:
        out = model.query.all()

    # 2. Get by Region 
    region = request.form.get('region')
    df_out = get_byRegion(region,df)

    #New
    out_reg = get_by_region(region, model, role)
    out_lang = out_reg

    # 3. Get by Language 
    lang = False
    lan = ['gridCheck1','gridCheck2','gridCheck3','gridCheck4','gridCheck5','gridCheck6','gridCheck7','gridCheck8','gridCheck9','gridCheck10','gridCheck11','gridCheck12','gridCheck13']
    lang_all = request.form.get('choice')
    if lang_all:

        for x in range(12):
            if len(request.form.getlist(lan[x]))>0:
                lan_input = request.form.get(lan[x])

                df_out = get_byLang(lan_input,df_out)
                #New
                if x>1:
                    out_lang_ = get_by_lang(lan_input,model)
                    out = get_intersection(out,out_lang_,model)
                else:
                    out = get_by_lang(lan_input,model)
                
                out_lang = out
                lang = True

    else:

        for x in range(12):

            if len(request.form.getlist(lan[x]))>0:
                lan_input = request.form.get(lan[x])
                df_out = get_byLang(lan_input,df_out)
                #New
                if x>1:
                    out_lang_ = get_by_lang(lan_input,model)
                    out = get_union(out,out_lang_,model)
                else:
                    out = get_by_lang(lan_input,model)
                
                out_lang = out
                lang = True

    #2nd intersection
    if lang == True:
        out = get_intersection(out_reg,out_lang,model)
    else:
        out = out_reg

    # 4. Get by Gender 
    gender = request.form.get('gender_enums')
    df_out = get_byGenger(gender,df_out)

    #New 
    out_gen = get_by_gender(gender,model)
    out = get_intersection(out,out_gen,model)

    df_team = df_team.drop_duplicates(
        subset = ['project_id', 'enumerator_id'], keep='first' ).reset_index(drop = True)
    
    df_eval = df_teval.drop_duplicates(
        subset = ['project_id', 'enum_id'], keep='first' ).reset_index(drop = True)




    # 5. Get by Project 
    project = request.form.get('project')
    df_out = get_byProject(df_out,df_eval,project)

    #Length 
    len_df = len(df_out)
    df_id = df_out[['gps_id']].to_numpy()
    df_pid = df_proj[['project_id']].to_numpy()







    # Fetch the data from your database
    team_field = out
    
    # Convert data to lists of dictionaries
    team_field_data = [f.__dict__ for f in team_field]

    # Create dataframes
    df_field = pd.DataFrame(team_field_data)

    # Drop SQLAlchemy metadata
    df_field = df_field.drop(columns=['_sa_instance_state'], errors='ignore')

    # Ensure column order
    df_field = df_field[sorted(df_field.columns)]  # Sort columns alphabetically, adjust as needed

    # Create in-memory CSV files
    csv_training = io.BytesIO()
    csv_field = io.BytesIO()

    # Write dataframes to CSV
    df_field.to_csv(csv_field, index=False, encoding='utf-8')

    # Ensure to seek to the beginning of each BytesIO object
    csv_field.seek(0)

    # Create a ZIP file in memory
    zip_buffer = io.BytesIO()
    with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
        # Add CSV files to the ZIP file
        zip_file.writestr('Enumerators.csv', csv_field.getvalue())

    # Seek to the beginning of the ZIP file
    zip_buffer.seek(0)

    # Create a response object and set its content type and disposition
    response = make_response(zip_buffer.getvalue())
    response.headers["Content-Disposition"] = "attachment; filename=Enumerators.zip"
    response.headers["Content-type"] = "application/zip"

    return response


@views.route('/supervisors', methods=['GET', 'POST'])
@login_required
def supervisors():
    
    all_users = User.query.all()
    all_quali = Personnel.query.filter_by(role='qualitative_enumerator').all()
    all_quant = Personnel.query.filter_by(role='quantitative_enumerator').all()
    all_super = Personnel.query.filter_by(role='supervisor').all()
    all_coord = Personnel.query.filter_by(role='coordinator').all()
    all_proj = Projects.query.all()
    all_team = Teams.query.all()
    projects = Projects.query.all()
    teams = Teams.query.all()

    # Convert SQLAlchemy query results to pandas DataFrames
    df_users = pd.DataFrame([vars(user) for user in all_users])
    df_quali = pd.DataFrame([vars(q) for q in all_quali])
    df_quant = pd.DataFrame([vars(q) for q in all_quant])
    df_super = pd.DataFrame([vars(s) for s in all_super])
    df_coord = pd.DataFrame([vars(c) for c in all_coord])
    df_proj = pd.DataFrame([{**vars(p), 'supervisors': ','.join([s.gps_id for s in p.supervisor_personnel]), 'enumerators': ','.join([e.gps_id for e in p.enumerator_personnel])} for p in all_proj])
    df_team = pd.DataFrame([vars(t) for t in all_team])

    sbach = Personnel.query.filter_by(role='supervisor').filter_by(qualification='BA or BSC').all()
    smas = Personnel.query.filter_by(role='supervisor').filter_by(qualification='MA or MSC').all()

    sbachp = int((len(sbach)/len(all_super))*100) if len(all_super) > 0 else 0
    smasp = int((len(smas)/len(all_super))*100) if len(all_super) > 0 else 0
    rsupers = get_with_reg(df_super)
    lsupers = get_with_lan(df_super)


    return render_template("supervisors.html", user=current_user,all_super=all_super,df_super=df_super,sbachp=sbachp,smasp=smasp,projects=projects,
                           teams=teams,df_proj=df_proj,rsupers=rsupers,lsupers=lsupers)


@views.route('/coordinators', methods=['GET', 'POST'])
@login_required
def coordinators():
        
    all_users = User.query.all()
    all_quali = Personnel.query.filter_by(role='qualitative_enumerator').all()
    all_quant = Personnel.query.filter_by(role='quantitative_enumerator').all()
    all_super = Personnel.query.filter_by(role='supervisor').all()
    all_coord = Personnel.query.filter_by(role='coordinator').all()
    all_proj = Projects.query.all()
    all_team = Teams.query.all()
    projects = Projects.query.all()
    teams = Teams.query.all()

    # Convert SQLAlchemy query results to pandas DataFrames
    df_users = pd.DataFrame([vars(user) for user in all_users])
    df_quali = pd.DataFrame([vars(q) for q in all_quali])
    df_quant = pd.DataFrame([vars(q) for q in all_quant])
    df_super = pd.DataFrame([vars(s) for s in all_super])
    df_coord = pd.DataFrame([vars(c) for c in all_coord])
    df_proj = pd.DataFrame([{**vars(p), 'supervisors': ','.join([s.gps_id for s in p.supervisor_personnel]), 'enumerators': ','.join([e.gps_id for e in p.enumerator_personnel])} for p in all_proj])
    df_team = pd.DataFrame([vars(t) for t in all_team])

    cbach = Personnel.query.filter_by(role='coordinator').filter_by(qualification='BA or BSC').all()
    cmas = Personnel.query.filter_by(role='coordinator').filter_by(qualification='MA or MSC').all()

    cbachp = int((len(cbach)/len(all_coord))*100) if len(all_coord) > 0 else 0
    cmasp = int((len(cmas)/len(all_coord))*100) if len(all_coord) > 0 else 0
    rcoors = get_with_reg(df_coord)
    lcoors = get_with_lan(df_coord)


    return render_template("coordinators.html", user=current_user,all_coord=all_coord,df_coord=df_coord,cbachp=cbachp,cmasp=cmasp,projects=projects,
                           teams=teams,df_proj=df_proj,rcoors=rcoors,lcoors=lcoors)

#capi_projects
@views.route('/capi_projects', methods=['GET', 'POST'])
@login_required
def capi_projects():

    #Need_cleanup

    all_users = User.query.all()
    all_quali = Personnel.query.filter_by(role='qualitative_enumerator').all()
    all_quant = Personnel.query.filter_by(role='quantitative_enumerator').all()
    all_super = Personnel.query.filter_by(role='supervisor').all()
    all_coord = Personnel.query.filter_by(role='coordinator').all()
    all_proj = Projects.query.all()
    all_team = Teams.query.all()
    projects = Projects.query.all()
    teams = Teams.query.all()
    t_eval = Enumerator_capi_training_evaluation.query.all()
    f_eval = Enumerator_capi_field_evaluation.query.all()

    capi_project = Projects.query.filter_by(project_type='capi quantitative').all()



    #New
    # team enumerator_id
    # Query to get unique combinations of column1 and column2
    #         Teams.project_id,
    #         Teams.enumerator_id
    #     .distinct()
    #     .subquery()

    # # Join with the original table to get the full rows based on unique column1 and column2 combinations
    #     (Teams.project_id == subquery.c.project_id) &
    #     (Teams.enumerator_id == subquery.c.enumerator_id)
    # ).all()
    

    # Evaluation 
    # Subquery to get the minimum id for each distinct combination of project_id and supervisor_id
    subquery = (
        db.session.query(
            func.min(Enumerator_capi_training_evaluation.id).label('min_id')
        )
        .group_by(Enumerator_capi_training_evaluation.project_id, Enumerator_capi_training_evaluation.enum_id)
        .subquery()
    )

    # Join the original table with the subquery to get the unique rows
    unique_rows_eval = (
        db.session.query(Enumerator_capi_training_evaluation)
        .join(
            subquery,
            Enumerator_capi_training_evaluation.id == subquery.c.min_id
        )
        .all()
    )

    tEval_unique = unique_rows_eval

    print(len(tEval_unique))

    # # Subquery to get the minimum id for each distinct combination of project_id and supervisor_id
    #         func.min(Enumerator_capi_field_evaluation.id).label('min_id')
    #     .group_by(Enumerator_capi_field_evaluation.project_id, Enumerator_capi_field_evaluation.enum_id)
    #     .subquery()

    # # Join the original table with the subquery to get the unique rows
    #     .join(
    #         subquery,
    #         Enumerator_capi_field_evaluation.id == subquery.c.min_id
    #     .all()





    # Subquery to get the minimum id for each distinct combination of project_id and enum_id
    subquery = (
        db.session.query(
            func.min(Enumerator_capi_field_evaluation.id).label('min_id'),
            Enumerator_capi_field_evaluation.project_id,
            Enumerator_capi_field_evaluation.enum_id
        )
        .group_by(
            Enumerator_capi_field_evaluation.project_id,
            Enumerator_capi_field_evaluation.enum_id
        )
        .subquery()
    )

    # Alias the subquery
    subquery_alias = aliased(subquery, name='subquery_alias')

    # Join the original table with the subquery to get the unique rows
    unique_rows_eval_f = (
        db.session.query(Enumerator_capi_field_evaluation)
        .join(
            subquery_alias,
            (Enumerator_capi_field_evaluation.id == subquery_alias.c.min_id)
            & (Enumerator_capi_field_evaluation.project_id == subquery_alias.c.project_id)
            & (Enumerator_capi_field_evaluation.enum_id == subquery_alias.c.enum_id)
        )
        .all()
    )

    # The unique rows based on the minimum id
    fEval_unique = unique_rows_eval_f



    print(len(fEval_unique))




    # Teams 
    # Subquery to get the minimum id for each distinct combination of project_id and supervisor_id
    subquery = (
        db.session.query(
            func.min(Teams.id).label('min_id')
        )
        .group_by(Teams.project_id, Teams.supervisor_id)
        .subquery()
    )

    # Join the original table with the subquery to get the unique rows
    unique_rows = (
        db.session.query(Teams)
        .join(
            subquery,
            Teams.id == subquery.c.min_id
        )
        .all()
    )

    # Assign the result to team_unique
    team_unique = unique_rows

    print(len(team_unique))

    if request.method == 'POST':
        if request.form.get("download_team_eval"):
            id_p = request.form['download_team_eval']

            # Fetch the data from your database
            team_training = Enumerator_capi_training_evaluation.query.filter_by(project_id=id_p).all()
            team_field = Enumerator_capi_field_evaluation.query.filter_by(project_id=id_p).all()
            

            # Convert data to lists of dictionaries
            team_training_data = [t.__dict__ for t in team_training]
            team_field_data = [f.__dict__ for f in team_field]

            # Convert data to lists of dictionaries
            team_training_data = [t.__dict__ for t in team_training]
            team_field_data = [f.__dict__ for f in team_field]

            # Create dataframes
            df_training = pd.DataFrame(team_training_data)
            df_field = pd.DataFrame(team_field_data)

            # Drop SQLAlchemy metadata
            df_training = df_training.drop(columns=['_sa_instance_state'], errors='ignore')
            df_field = df_field.drop(columns=['_sa_instance_state'], errors='ignore')

            # Ensure column order
            df_training = df_training[sorted(df_training.columns)]  # Sort columns alphabetically, adjust as needed
            df_field = df_field[sorted(df_field.columns)]  # Sort columns alphabetically, adjust as needed

            # Create in-memory CSV files
            csv_training = io.BytesIO()
            csv_field = io.BytesIO()

            # Write dataframes to CSV
            df_training.to_csv(csv_training, index=False, encoding='utf-8')
            df_field.to_csv(csv_field, index=False, encoding='utf-8')

            # Ensure to seek to the beginning of each BytesIO object
            csv_training.seek(0)
            csv_field.seek(0)

            # Create a ZIP file in memory
            zip_buffer = io.BytesIO()
            with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
                # Add CSV files to the ZIP file
                zip_file.writestr('team_training.csv', csv_training.getvalue())
                zip_file.writestr('team_field.csv', csv_field.getvalue())

            # Seek to the beginning of the ZIP file
            zip_buffer.seek(0)

            # Create a response object and set its content type and disposition
            response = make_response(zip_buffer.getvalue())
            response.headers["Content-Disposition"] = "attachment; filename=team_data.zip"
            response.headers["Content-type"] = "application/zip"

            return response

        elif request.form.get("download_all"):

            # Fetch the data from your database
            team_training = Enumerator_capi_training_evaluation.query.all()
            team_field = Enumerator_capi_field_evaluation.query.all()
            

            # Convert data to lists of dictionaries
            team_training_data = [t.__dict__ for t in team_training]
            team_field_data = [f.__dict__ for f in team_field]

            # Convert data to lists of dictionaries
            team_training_data = [t.__dict__ for t in team_training]
            team_field_data = [f.__dict__ for f in team_field]

            # Create dataframes
            df_training = pd.DataFrame(team_training_data)
            df_field = pd.DataFrame(team_field_data)

            # Drop SQLAlchemy metadata
            df_training = df_training.drop(columns=['_sa_instance_state'], errors='ignore')
            df_field = df_field.drop(columns=['_sa_instance_state'], errors='ignore')

            # Ensure column order
            df_training = df_training[sorted(df_training.columns)]  # Sort columns alphabetically, adjust as needed
            df_field = df_field[sorted(df_field.columns)]  # Sort columns alphabetically, adjust as needed

            # Create in-memory CSV files
            csv_training = io.BytesIO()
            csv_field = io.BytesIO()

            # Write dataframes to CSV
            df_training.to_csv(csv_training, index=False, encoding='utf-8')
            df_field.to_csv(csv_field, index=False, encoding='utf-8')

            # Ensure to seek to the beginning of each BytesIO object
            csv_training.seek(0)
            csv_field.seek(0)

            # Create a ZIP file in memory
            zip_buffer = io.BytesIO()
            with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
                # Add CSV files to the ZIP file
                zip_file.writestr('team_training.csv', csv_training.getvalue())
                zip_file.writestr('team_field.csv', csv_field.getvalue())

            # Seek to the beginning of the ZIP file
            zip_buffer.seek(0)

            # Create a response object and set its content type and disposition
            response = make_response(zip_buffer.getvalue())
            response.headers["Content-Disposition"] = "attachment; filename=team_data.zip"
            response.headers["Content-type"] = "application/zip"

            return response

       



    return render_template("capi_projects.html", user=current_user,capi_project=capi_project,t_eval=t_eval,f_eval=f_eval,team_unique=team_unique,
                           tEval_unique=tEval_unique,fEval_unique=fEval_unique)

#cati_projects
@views.route('/cati_projects', methods=['GET', 'POST'])
@login_required
def cati_projects():

    
    
    all_users = User.query.all()
    all_quali = Personnel.query.filter_by(role='qualitative_enumerator').all()
    all_quant = Personnel.query.filter_by(role='quantitative_enumerator').all()
    all_super = Personnel.query.filter_by(role='supervisor').all()
    all_coord = Personnel.query.filter_by(role='coordinator').all()
    all_proj = Projects.query.all()
    all_team = Teams.query.all()
    projects = Projects.query.all()
    teams = Teams.query.all()
    t_eval = Enumerator_cati_training_evaluation.query.all()
    f_eval = Enumerator_cati_field_evaluation.query.all()


    
    cati_project = Projects.query.filter_by(project_type='cati quantitative').all()


    # Evaluation 
    # Subquery to get the minimum id for each distinct combination of project_id and supervisor_id
    subquery = (
        db.session.query(
            func.min(Enumerator_cati_training_evaluation.id).label('min_id')
        )
        .group_by(Enumerator_cati_training_evaluation.project_id, Enumerator_cati_training_evaluation.enum_id)
        .subquery()
    )

    # Join the original table with the subquery to get the unique rows
    unique_rows_eval = (
        db.session.query(Enumerator_cati_training_evaluation)
        .join(
            subquery,
            Enumerator_cati_training_evaluation.id == subquery.c.min_id
        )
        .all()
    )

    tEval_unique = unique_rows_eval

    print(len(tEval_unique))


    # Subquery to get the minimum id for each distinct combination of project_id and enum_id
    subquery = (
        db.session.query(
            func.min(Enumerator_cati_field_evaluation.id).label('min_id'),
            Enumerator_cati_field_evaluation.project_id,
            Enumerator_cati_field_evaluation.enum_id
        )
        .group_by(
            Enumerator_cati_field_evaluation.project_id,
            Enumerator_cati_field_evaluation.enum_id
        )
        .subquery()
    )

    # Alias the subquery
    subquery_alias = aliased(subquery, name='subquery_alias')

    # Join the original table with the subquery to get the unique rows
    unique_rows_eval_f = (
        db.session.query(Enumerator_cati_field_evaluation)
        .join(
            subquery_alias,
            (Enumerator_cati_field_evaluation.id == subquery_alias.c.min_id)
            & (Enumerator_cati_field_evaluation.project_id == subquery_alias.c.project_id)
            & (Enumerator_cati_field_evaluation.enum_id == subquery_alias.c.enum_id)
        )
        .all()
    )

    # The unique rows based on the minimum id
    fEval_unique = unique_rows_eval_f



    print(len(fEval_unique))




    # Teams 
    # Subquery to get the minimum id for each distinct combination of project_id and supervisor_id
    subquery = (
        db.session.query(
            func.min(Teams.id).label('min_id')
        )
        .group_by(Teams.project_id, Teams.supervisor_id)
        .subquery()
    )

    # Join the original table with the subquery to get the unique rows
    unique_rows = (
        db.session.query(Teams)
        .join(
            subquery,
            Teams.id == subquery.c.min_id
        )
        .all()
    )

    # Assign the result to team_unique
    team_unique = unique_rows

    if request.method == 'POST':
        if request.form.get("download_team_eval"):
            id_p = request.form['download_team_eval']

            # Fetch the data from your database
            team_training = Enumerator_cati_training_evaluation.query.filter_by(project_id=id_p).all()
            team_field = Enumerator_cati_field_evaluation.query.filter_by(project_id=id_p).all()
            

            # Convert data to lists of dictionaries
            team_training_data = [t.__dict__ for t in team_training]
            team_field_data = [f.__dict__ for f in team_field]

            # Convert data to lists of dictionaries
            team_training_data = [t.__dict__ for t in team_training]
            team_field_data = [f.__dict__ for f in team_field]

            # Create dataframes
            df_training = pd.DataFrame(team_training_data)
            df_field = pd.DataFrame(team_field_data)

            # Drop SQLAlchemy metadata
            df_training = df_training.drop(columns=['_sa_instance_state'], errors='ignore')
            df_field = df_field.drop(columns=['_sa_instance_state'], errors='ignore')

            # Ensure column order
            df_training = df_training[sorted(df_training.columns)]  # Sort columns alphabetically, adjust as needed
            df_field = df_field[sorted(df_field.columns)]  # Sort columns alphabetically, adjust as needed

            # Create in-memory CSV files
            csv_training = io.BytesIO()
            csv_field = io.BytesIO()

            # Write dataframes to CSV
            df_training.to_csv(csv_training, index=False, encoding='utf-8')
            df_field.to_csv(csv_field, index=False, encoding='utf-8')

            # Ensure to seek to the beginning of each BytesIO object
            csv_training.seek(0)
            csv_field.seek(0)

            # Create a ZIP file in memory
            zip_buffer = io.BytesIO()
            with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
                # Add CSV files to the ZIP file
                zip_file.writestr('team_training.csv', csv_training.getvalue())
                zip_file.writestr('team_field.csv', csv_field.getvalue())

            # Seek to the beginning of the ZIP file
            zip_buffer.seek(0)

            # Create a response object and set its content type and disposition
            response = make_response(zip_buffer.getvalue())
            response.headers["Content-Disposition"] = "attachment; filename=team_data.zip"
            response.headers["Content-type"] = "application/zip"

            return response

        elif request.form.get("download_all"):

            # Fetch the data from your database
            team_training = Enumerator_cati_training_evaluation.query.all()
            team_field = Enumerator_cati_field_evaluation.query.all()
            

            # Convert data to lists of dictionaries
            team_training_data = [t.__dict__ for t in team_training]
            team_field_data = [f.__dict__ for f in team_field]

            # Convert data to lists of dictionaries
            team_training_data = [t.__dict__ for t in team_training]
            team_field_data = [f.__dict__ for f in team_field]

            # Create dataframes
            df_training = pd.DataFrame(team_training_data)
            df_field = pd.DataFrame(team_field_data)

            # Drop SQLAlchemy metadata
            df_training = df_training.drop(columns=['_sa_instance_state'], errors='ignore')
            df_field = df_field.drop(columns=['_sa_instance_state'], errors='ignore')

            # Ensure column order
            df_training = df_training[sorted(df_training.columns)]  # Sort columns alphabetically, adjust as needed
            df_field = df_field[sorted(df_field.columns)]  # Sort columns alphabetically, adjust as needed

            # Create in-memory CSV files
            csv_training = io.BytesIO()
            csv_field = io.BytesIO()

            # Write dataframes to CSV
            df_training.to_csv(csv_training, index=False, encoding='utf-8')
            df_field.to_csv(csv_field, index=False, encoding='utf-8')

            # Ensure to seek to the beginning of each BytesIO object
            csv_training.seek(0)
            csv_field.seek(0)

            # Create a ZIP file in memory
            zip_buffer = io.BytesIO()
            with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
                # Add CSV files to the ZIP file
                zip_file.writestr('team_training.csv', csv_training.getvalue())
                zip_file.writestr('team_field.csv', csv_field.getvalue())

            # Seek to the beginning of the ZIP file
            zip_buffer.seek(0)

            # Create a response object and set its content type and disposition
            response = make_response(zip_buffer.getvalue())
            response.headers["Content-Disposition"] = "attachment; filename=team_data.zip"
            response.headers["Content-type"] = "application/zip"

            return response

    

    

    return render_template("cati_projects.html", user=current_user,capi_project=cati_project,t_eval=t_eval,f_eval=f_eval,team_unique=team_unique,
                           tEval_unique=tEval_unique,fEval_unique=fEval_unique)

# cati_evaluations
@views.route('/cati_evaluations', methods=['GET', 'POST'])
@login_required
def cati_evaluations():


    return render_template("cati_evaluations.html", user=current_user)

# capi_evaluations
@views.route('/capi_evaluations', methods=['GET', 'POST'])
@login_required
def capi_evaluations():


    return render_template("capi_evaluations.html", user=current_user)


# cati_evaluations
@views.route('/users_profile', methods=['GET', 'POST'])
@login_required
def users_profile():


    return render_template("users_profile.html", user=current_user)


# @views.route('/download', methods=['POST'])

# @views.route('/download')


@views.route('/download', methods=['GET'])
@login_required
def download():
    # Fetch data
    all_quali = Personnel.query.filter_by(role='qualitative_enumerator').all()
    all_quant = Personnel.query.filter_by(role='quantitative_enumerator').all()
    projects = Projects.query.all()

    # Create a CSV file in memory
    output = io.StringIO()
    writer = csv.writer(output)

    # Define CSV headers
    headers = ['Type','ID','First Name','Middle Name','Last Name','Sex','Age','Phone Main','Email','TIN','Region','Language','Projects']

    # Adjust these headers based on your data
    writer.writerow(headers)

    # Write qualitative enumerators data
    for quali in all_quali:
                
        writer.writerow(['Qualitative', quali.gps_id, quali.firstName, quali.middleName, quali.lastName, quali.sex, quali.age, quali.phone_main, quali.email, quali.tin, quali.region, quali.language])  # Adjust field names
    # Write quantitative enumerators data
    for quant in all_quant:
        project = ''
        for pro in projects:
            if quant in pro.enumerator_personnel:
               project = project+str(pro.project_name)+"\n"

        writer.writerow(['Quantitative', quant.gps_id, quant.firstName, quant.middleName, quant.lastName, quant.sex, quant.age, quant.phone_main, quant.email, quant.tin, quant.region, quant.language,project])  # Adjust field names

    # Move to the start of the StringIO buffer
    output.seek(0)

    # Send the file to the client
    return send_file(
        io.BytesIO(output.getvalue().encode('utf-8')),
        mimetype='text/csv',
        as_attachment=True,
        download_name='combined_data.csv'  # Name of the CSV file
    )



# cati_evaluations

@views.route('/download_list', methods=['GET'])
@login_required
def download_list(): 
    # Debug print statements

    # Get the GPS ID from the form
    gps_id = request.form.get('search_download')
    if not gps_id:
        return "No GPS ID provided", 400  # Return a 400 Bad Request if GPS ID is not provided

    projects = Projects.query.all()

    # Fetch the specific data entry from the database
    out_d = Personnel.query.filter_by(role='quantitative_enumerator').filter_by(gps_id=gps_id).first_or_404()

    # Create a CSV file in memory
    output = io.StringIO()
    writer = csv.writer(output)

    # Define CSV headers
    headers = ['Position', 'ID', 'First Name', 'Middle Name', 'Last Name', 'Sex', 'Age', 'Phone Main', 'Email', 'TIN', 'Region', 'Language', 'Projects']
    writer.writerow(headers)

    # Add data for the requested model
    project = ''
    for pro in projects:
        if out_d in pro.enumerator_personnel:
            project += pro.project_name + "\n"

    # Write the data row
    writer.writerow([out_d.position, out_d.gps_id, out_d.firstName, out_d.middleName, out_d.lastName, out_d.sex, out_d.age, out_d.phone_main, out_d.email, out_d.tin, out_d.region, out_d.language])  # Adjust field names

    # Move to the start of the StringIO buffer
    output.seek(0)

    # Send the file to the client
    return send_file(
        io.BytesIO(output.getvalue().encode('utf-8')),
        mimetype='text/csv',
        as_attachment=True,
        download_name='data.csv'  # Name of the CSV file
    )



#cati_evaluations
# @views.route('/enumerators', methods=['GET', 'POST'])
# @login_required



#capi_projects
# @views.route('/c', methods=['GET', 'POST'])
# @login_required




@views.route('/create_project', methods=['GET', 'POST'])
@login_required
def create_project():


    all_users = User.query.all()
    all_quali = Personnel.query.filter_by(role='qualitative_enumerator').all()
    all_quant = Personnel.query.filter_by(role='quantitative_enumerator').all()
    all_super = Personnel.query.filter_by(role='supervisor').all()
    all_coord = Personnel.query.filter_by(role='coordinator').all()
    all_proj = Projects.query.all()
    all_team = Teams.query.all()
    projects = Projects.query.all()
    teams = Teams.query.all()
    ongoing_project = Projects.query.filter_by(project_status='Ongoing').all()
    all_supervisors = Personnel.query.filter_by(role='supervisor').all()
    print('_________________________________________________________')
    print('Outside')
    print('_________________________________________________________')

    # Group teams by project_id
    teams_by_project = {}
    for team in teams:
        teams_by_project.setdefault(team.project_id, []).append(team)

    context = {
        'projects': projects,
        'teams_by_project': teams_by_project,
    }

    # Define the DataFrame with specified columns
    #     'project_id': [],
    #     'project_name': [],           # String
    #     'project_type': [],           # String
    #     'start_date': [],             # Date
    #     'end_date': [],               # Date
    #     'project_description': [],    # String
    #     'project_status': [],         # String
    #     'enums': [],             # List
    #     'supers': [],                 # List
    #     'coor': []                    # List


    # Create the DataFrame


    df_project_toadd = pd.DataFrame(columns=[
        "project_name", "project_type", "start_date", "end_date",
        "project_description", "project_status", "qual_enums",
        "superv", "coor"
    ], dtype="object")

    if request.method == 'POST':

        if request.form.get("project_general_info"):

            project_name = request.form.get('project_name')
            project_type = request.form.get('project_type')
            start_date = request.form.get('start_date')
            end_date = request.form.get('end_date')
            project_description = request.form.get('project_description')
            project_status = request.form.get('project_status')
            qual_enums = request.form.getlist('qual_enums[]')
            quant_enums = request.form.getlist('quant_enums[]')
            superv = request.form.getlist('super[]')
            coor = request.form.getlist('coor[]')

            if len(project_name)<=4:
                flash('Please write a project name.', category='error')
            elif len(start_date) <=0:
                flash('Please write a start date.', category='error')
            elif len(end_date) <=0:
                flash('Please write a end date.', category='error')
            elif len(project_description) <=0:
                flash('Please write a description for the project.', category='error')
            elif len(superv) <=0:
                flash('Please select supervisors for the project.', category='error')
            elif len(qual_enums) <=0 and len(quant_enums) <=0:
                flash('Please select enumerators for the project.', category='error')

            else:


                # Get the last entry in the Projects table
                last_project = Projects.query.order_by(Projects.id.desc()).first()  # Assuming 'id' is the primary key or auto-increment column
                
                if last_project:
                    project_id = last_project.project_id  # Replace 'project_id' with the actual column name

                    current_year = date.today().year
                    year=str(current_year)
                    new_i = project_id.split("_")
                    last_id = int(new_i[len(new_i)-1])
                    last_id+=1
                    new_id = str(last_id)
                    newPid = 'Project'+year[-2:]+'_'+ new_id

                else:
                    new_i = '1'
                    newPid = 'Project'+year[-2:]+'_'+new_i
                    print("No entries in the Projects table.")

                combined_list = qual_enums + quant_enums
                enums = combined_list

                if project_type =='capi_quant':
                    enumer = quant_enums
                    enum_name = get_name(Personnel,enumer)
                elif project_type =='capi_qual':
                    enumer = qual_enums
                    enum_name = get_name(Personnel,enumer)
                elif project_type =='cati_quant':
                    enumer = qual_enums
                    enum_name = get_name(Personnel,enumer)
                elif project_type =='cati_qual':
                    enumer = qual_enums
                    enum_name = get_name(Personnel,enumer)
            
                supervi = superv
                super_name = get_name(Personnel,superv)

                enums_name = get_name_both(Personnel,Personnel,enums)

                # Create a new Project
                superv_objects = Personnel.query.filter(Personnel.gps_id.in_(superv)).all() if superv else []
                enums_objects = Personnel.query.filter(Personnel.gps_id.in_(enums)).all() if enums else []
                new_project = Projects(project_id=newPid,project_type=project_type,project_name=project_name,start_date=start_date, 
                                       end_date=end_date,description=project_description,supervisor_personnel=superv_objects,enumerator_personnel=enums_objects,
                                       project_status=project_status)
                

                # Print the type of each variable
                print(type(enumer))    # <class 'int'>
                print(type(superv))    # <class 'str'>
                print(type(end_date))  # <class 'float'>

                
                # Example: Adding a sample row to test

                df_project_toadd.loc[0] = [
                    newPid,
                    project_type,
                    start_date,
                    end_date,
                    project_description,
                    project_status,
                    list(enumer),  # Store lists directly
                    list(superv),  # Store lists directly
                    coor           # Store as-is
                ]

                try:
                    db.session.add(new_project)
                    db.session.commit()

                    return render_template("create_team.html", user=current_user,qual_enums=all_quali,quant_enums=all_quant,super=all_super,
                                    coor=all_coord,project_id=newPid,project_type=project_type,project_name=project_name,start_date=start_date,
                                    end_date=end_date,description=project_description,supervisors=superv,enumerators=enums,project_status=project_status,
                                    project=all_proj,teams=all_team,teams_by_project=teams_by_project,enumer=enumer,supervi=supervi,enum_name=enum_name,
                                    super_name=super_name,p_id=newPid)
                except Exception as e:
                    db.session.rollback()  # Roll back the transaction in case of error
                    return f"An error occurred: {str(e)}"


            

        elif request.form.get("show_team"):


            print('_____________________P_id____________________________________')
            print(request.form.get('show_team'))
            print('_____________________P_id____________________________________')

            project_id = request.form.get('show_team')
            specific_project = Projects.query.filter_by(project_id=project_id).first()
            # Check if the project exists and access its data
            if specific_project:
                
                project_name = specific_project.project_name

                project_type = specific_project.project_type
                start_date = specific_project.start_date
                end_date = specific_project.end_date
                project_description = specific_project.description
                project_status = specific_project.project_status
                enumerators = specific_project.enumerators
                
                enum_id = get_list(enumerators)
                supervisor = specific_project.supervisors
                super_id = get_list(supervisor)
                print('_________________')
                print('_________________')
                print(type(enumerators))
                print(type(enum_id))
                print(type(supervisor))
                print(type(super_id))
                print('_________________')
                print('_________________')
                print('_________________')




                project_in_teams = Teams.query.filter_by(project_id=project_id).first()
                project_in_eval_cp = Enumerator_capi_training_evaluation.query.filter_by(project_id=project_id).first()
                project_in_eval_ct = Enumerator_cati_training_evaluation.query.filter_by(project_id=project_id).first()

                

                if project_in_eval_cp or project_in_eval_ct:

                    clear_flash_messages()
                    flash('Finalized project!', category='error')
                    


                elif project_in_teams:
                    print('________________')
                    flash('Project yet not finalized project!', category='error')

                else:

                    clear_flash_messages()
                    flash('Team has not been created yet!', category='warning')

                    enums_name = get_name_both(Personnel,Personnel,enum_id)
                    supervi = super_id
                    super_name = get_name(Personnel,super_id)

                    
                    return render_template("create_team.html", user=current_user,qual_enums=all_quali,quant_enums=all_quant,super=all_super,
                        coor=all_coord,project_id=project_id,project_type=project_type,project_name=project_name,start_date=start_date,
                        end_date=end_date,description=project_description,supervisors=super_id,enumerators=enum_id,project_status=project_status,
                        project=all_proj,teams=all_team,teams_by_project=teams_by_project,enumer=enum_id,supervi=supervi,enum_name=enums_name,
                        super_name=super_name,p_id=project_id)


            else:
                print("Project not found.")

                

            return render_template("create_project.html", user=current_user,qual_enums=all_quali,quant_enums=all_quant,super=all_super,coor=all_coord,project=all_proj,
                                   teams=all_team,teams_by_project=teams_by_project)
        



        elif request.form.get("delete_project"):


            project_id = request.form.get('delete_project')
            specific_project = Projects.query.filter_by(project_id=project_id).first()
            table_name = 'projects'
            # Check if the project exists and access its data
            if specific_project:
                
                project_name = specific_project.project_name
                project_type = specific_project.project_type
                start_date = specific_project.start_date
                end_date = specific_project.end_date
                project_description = specific_project.description
                project_status = specific_project.project_status
                enumerators = specific_project.enumerators
                supervisor = specific_project.supervisors


                project_in_teams = Teams.query.filter_by(project_id=project_id).first()
                project_in_eval_cp = Enumerator_capi_training_evaluation.query.filter_by(project_id=project_id).first()
                project_in_eval_ct = Enumerator_cati_training_evaluation.query.filter_by(project_id=project_id).first()

                

                if project_in_eval_cp or project_in_eval_ct:

                    clear_flash_messages()
                    flash('You can not delete this project!', category='error')

                elif project_in_teams:
                    clear_flash_messages()
                    flash('You can not delete this project from here!', category='error')

                else:
                    
                    try:

                        sql = "DELETE FROM projects WHERE project_id = %s"
                        db.engine.execute(sql, (project_id,))
                        print(f"Row(s) matching condition 'project_id={project_id}' successfully deleted from 'projects'.")

                        clear_flash_messages()
                        flash('Project'+project_name + 'is successfully deleted/', category='error')

                        all_proj = Projects.query.all()
                        all_team = Teams.query.all()
                        projects = Projects.query.all()
                        teams = Teams.query.all()

                        # Group teams by project_id
                        teams_by_project = {}
                        for team in teams:
                            teams_by_project.setdefault(team.project_id, []).append(team)

                        context = {
                            'projects': projects,
                            'teams_by_project': teams_by_project,
                        }

                        
                        rendered_html = render_template("create_project.html", user=current_user,qual_enums=all_quali,quant_enums=all_quant,super=all_super,coor=all_coord,project=all_proj,
                                    teams=all_team,teams_by_project=teams_by_project)

                        return {"html": rendered_html}


                    except Exception as e:
                        print(f"Error deleting row: {e}")

            else:
                print("Project not found.")



            return render_template("create_project.html", user=current_user,qual_enums=all_quali,quant_enums=all_quant,super=all_super,coor=all_coord,project=all_proj,
                                   teams=all_team,teams_by_project=teams_by_project)




        elif request.form.get("additional_team"):

            print('_____________________P_id____________________________________')
            print(request.form.get('additional_team'))
            print('_____________________P_id____________________________________')

            project_id = request.form.get('additional_team')
            specific_project = Projects.query.filter_by(project_id=project_id).first()
            # Check if the project exists and access its data
            if specific_project:
                
                project_name = specific_project.project_name
                project_type = specific_project.project_type
                start_date = specific_project.start_date
                end_date = specific_project.end_date
                project_description = specific_project.description
                project_status = specific_project.project_status
                enum_id = [e.gps_id for e in specific_project.enumerator_personnel]
                enumerators = specific_project.enumerator_personnel
                supervisor = [s.gps_id for s in specific_project.supervisor_personnel]
                super_id = get_list(supervisor)


                print('_________________')
                print('_________________')
                print(enumerators)
                print(type(enumerators))
                print(enum_id)
                print(type(enum_id))
                print(supervisor)
                print(type(supervisor))
                print(super_id)
                print(type(super_id))
                print('_________________')
                print('_________________')
                print('_________________')






                qual_enums = request.form.getlist('qual_enums[]')
                quant_enums = request.form.getlist('quant_enums[]')
                superv_add = request.form.getlist('super[]')
                coor = request.form.getlist('coor[]')
                

                if len(superv_add) <=0 and len(qual_enums) <=0 and len(quant_enums) <=0 and len(coor):
                    flash('No data entered.', category='error')

                else:
                    if len(qual_enums)>0 or len(quant_enums)>0:
                        combined_list = qual_enums + quant_enums
                        enums_additional = combined_list

                        enums_all = combine(enums_additional,enum_id)
                    else:
                        enums_all = enum_id

                    if len(superv_add)>0:
                        super_all = combine(superv_add ,super_id)
                    else:
                        super_all = super_id   

                    enums_name = get_name_both(Personnel,Personnel,enums_all)
                    super_name = get_name(Personnel,super_all)


                    updated_data = {
                        
                        "project_name": project_name,
                        "project_type": project_type,
                        "start_date": start_date,
                        "end_date": end_date,
                        "description": project_description,
                        "supervisors": super_all,
                        "enumerators": enums_all,
                        "project_status": project_status
                    }

                    print("-----------------------------------")
                    print("-----------------------------------")
                    print("-----------------------------------")
                    for key, value in updated_data.items():

                        print(value)
                        print('+++++++++++++')
                    print("-----------------------------------")
                    print("-----------------------------------")
                    print(enums_all)
                    print(type(enums_all))
                    print(super_all)
                    print(type(super_all))
                    print("-----------------------------------")

                update_project(project_id, updated_data)


                project_id = request.form.get('additional_team')
                specific_project = Projects.query.filter_by(project_id=project_id).first()

                project_name = specific_project.project_name
                print(f"Project Name: {specific_project.project_name}")
                project_type = specific_project.project_type
                print(f"Project Type: {specific_project.project_type}")
                start_date = specific_project.start_date
                print(f"Start Date: {specific_project.start_date}")
                end_date = specific_project.end_date
                print(f"End Date: {specific_project.end_date}")
                project_description = specific_project.description
                print(f"Description: {specific_project.description}")
                project_status = specific_project.project_status
                print(f"Status: {specific_project.project_status}")
                enum = [e.gps_id for e in specific_project.enumerator_personnel]
                enumerators = specific_project.enumerator_personnel
                print(f"Qualitative Enumerators: {enum}")
                supervisor = [s.gps_id for s in specific_project.supervisor_personnel]
                superv = get_list(supervisor)
                print(f"Personnel: {specific_project.supervisors}")

                print("-----------------------------------")
                print("-----------------------------------")
                print("-----------------------------------")
                print("-----------------------------------")
                print("-----------------------------------")
                print("-----------------------------------")
                print("-----------------------------------")
                print("-----------------------------------")
                print("-----------------------------------")
                print("-----------------------------------")
                print(enum)
                print(superv)

            else:
                print("Project not found.")

            



            return render_template("create_team.html", user=current_user,qual_enums=all_quali,quant_enums=all_quant,super=all_super,
                                    coor=all_coord,project_id=project_id,project_type=project_type,project_name=project_name,start_date=start_date,
                                    end_date=end_date,description=project_description,supervisors=super_all,enumerators=enums_all,project_status=project_status,
                                    project=all_proj,teams=all_team,teams_by_project=teams_by_project,enumer=enums_all,supervi=super_all,enum_name=enums_name,
                                    super_name=super_name,p_id=project_id)




        elif request.form.get("project_team"):

            print('_____________________P_id____________________________________')
            print(request.form.get('project_team'))
            print('_____________________P_id____________________________________')


            project_id = request.form.get('project_team')
            specific_project = Projects.query.filter_by(project_id=project_id).first()

            project_name = specific_project.project_name
            project_type = specific_project.project_type
            start_date = specific_project.start_date
            end_date = specific_project.end_date
            project_description = specific_project.description
            project_status = specific_project.project_status
            enumerators = specific_project.enumerators
            enum_id = get_list(enumerators)
            print('__________________________enumerators_____________________________________________')
            print(enumerators)
            print(len(enumerators))
            print(type(enumerators))
            print('__________________________enumerators_____________________________________________')
            print(enum_id)
            print(len(enum_id))
            print(type(enum_id))
            print('__________________________enumerators_____________________________________________')



            supervisor = specific_project.supervisors
            super_id = get_list(supervisor)
            print('__________________________supervisor_____________________________________________')
            print(supervisor)
            print(len(supervisor))
            print(type(supervisor))
            print('__________________________supervisor_____________________________________________')
            print(super_id)
            print(len(super_id))
            print(type(super_id))
            print('__________________________supervisor_____________________________________________')




            enums_name = get_name_both(Personnel,Personnel,enum_id)
            super_name = get_name(Personnel,super_id)





            return render_template("create_team.html", user=current_user,qual_enums=all_quali,quant_enums=all_quant,super=all_super,
                                    coor=all_coord,project_id=project_id,project_type=project_type,project_name=project_name,start_date=start_date,
                                    end_date=end_date,description=project_description,supervisors=super_id,enumerators=enum_id,project_status=project_status,
                                    project=all_proj,teams=all_team,teams_by_project=teams_by_project,enumer=enum_id,supervi=super_id,enum_name=enums_name,
                                    super_name=super_name,p_id=project_id)




    return render_template("create_project.html", user=current_user,qual_enums=all_quali,quant_enums=all_quant,super=all_super,coor=all_coord,project=all_proj,
                           teams=all_team,teams_by_project=teams_by_project)





def update_project(project_id, updated_data):
    try:
        # Query the specific project using project_id
        project = Projects.query.filter_by(project_id=project_id).first()

        # Check if the project exists
        if project is None:
            print(f"Project with ID '{project_id}' not found.")
            return f"Project with ID '{project_id}' not found."

        # Update project fields
        for key, value in updated_data.items():
            if hasattr(project, key):
                setattr(project, key, value)  # Dynamically update attributes
            else:
                print(f"Warning: Project has no attribute '{key}'.")

        # Commit changes
        db.session.commit()
        print(f"Project '{project_id}' successfully updated.")
        return f"Project '{project_id}' successfully updated."

    except Exception as e:
        db.session.rollback()  # Rollback if an error occurs
        print(f"Error updating project: {e}")
        return f"Error updating project: {e}"





# # Assuming you have a database model `Projects` and `db` is your SQLAlchemy instance
#         # Fetch the project with the given ID
        
#         # Update project attributes with the provided data
#         project.project_type = updated_data.get("project_type", project.project_type)
#         project.project_name = updated_data.get("project_name", project.project_name)
#         project.start_date = updated_data.get("start_date", project.start_date)
#         project.end_date = updated_data.get("end_date", project.end_date)
#         project.description = updated_data.get("description", project.description)
#         if "supervisors" in updated_data:
#             project.supervisor_personnel = Personnel.query.filter(Personnel.gps_id.in_(updated_data["supervisors"])).all()
#         if "enumerators" in updated_data:
#             project.enumerator_personnel = Personnel.query.filter(Personnel.gps_id.in_(updated_data["enumerators"])).all()
#         project.project_status = updated_data.get("project_status", project.project_status)

#         # Commit the changes to the database

#         # Optionally, render a template or return a success message



def combine(array1,array2):

    n = len(array1)+len(array2)


    # Using range() to create a list of numbers from 0 to n-1
    my_list = list(range(n))

    print('-------------------------------Array1-----------------------------------------')
    print(array1)
    print('-------------------------------Array2-----------------------------------------')
    print(array2)
    print('-------------------------------Array2-----------------------------------------')
    
    all_array = np.empty(n, dtype='U100')

    for i in range(len(array1)):
        all_array[i] = array1[i]
        my_list[i] = array1[i]

    for l in range(len(array2)):
        all_array[len(array1)+l] = array2[l]
        my_list[len(array1)+l] = array2[l]


    print('-------------------------------Array1 combined-----------------------------------------')
    print(array1)
    print('-------------------------------Array2 combined-----------------------------------------')
    print(array2)
    print('-------------------------------Array2 combined-----------------------------------------')


    return my_list





def clear_flash_messages():
    session.pop('_flashes', None) 



@views.route('/create_profile', methods=['GET', 'POST'])
@login_required
def create_profile():
    ongoing_project = Projects.query.filter_by(project_status='Ongoing').all()
    all_supervisors = Personnel.query.filter_by(role='supervisor').all()
    return render_template("create_profile.html", user=current_user, ongoing_project=ongoing_project, all_supervisors=all_supervisors)

@views.route('/get_supervisors', methods=['POST'])
def get_supervisors():
    data = request.get_json()
    project_id = data.get('project_id')
    
    # Sample query logic: Modify according to your actual schema
    # Example: Fetching supervisors based on the project_id
    supervisors = Personnel.query.filter_by(role='supervisor').filter_by(project_id=project_id).all()
    
    # Convert to JSON serializable format
    supervisor_list = [{'id': supervisor.id, 'name': supervisor.name} for supervisor in supervisors]
    
    return jsonify({'supervisors': supervisor_list})
