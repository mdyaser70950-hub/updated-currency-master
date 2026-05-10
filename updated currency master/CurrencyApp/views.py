from django.shortcuts import render, redirect
from django.contrib import messages
from django.http import HttpResponse
from django.core.files.storage import FileSystemStorage
from datetime import datetime
import pymysql
from forex_python.converter import CurrencyRates, RatesNotAvailableError
import xml.etree.ElementTree as ET

cr = CurrencyRates()

def UserLogin(request):
    if request.method == 'GET':
        return render(request, 'UserLogin.html')

def index(request):
    if request.method == 'GET':
        return render(request, 'index.html')

def Signup(request):
    if request.method == 'GET':
        return render(request, 'Signup.html')

def Aboutus(request):
    if request.method == 'GET':
        return render(request, 'Aboutus.html')

import pymysql
from django.shortcuts import render

def SignupAction(request):
    if request.method == 'POST':
        username = request.POST.get('t1')
        password = request.POST.get('t2')
        contact = request.POST.get('t3')
        email = request.POST.get('t4')
        address = request.POST.get('t5')

        status = 'none'

        # First connection: Check if username exists
        con = pymysql.connect(host='127.0.0.1', port=3306, user='root', password='', database='Currency', charset='utf8')
        cur = con.cursor()
        cur.execute("SELECT username FROM signup WHERE username=%s", (username,))
        row = cur.fetchone()
        if row:
            status = 'Given Username already exists'
        cur.close()
        con.close()

        # Second connection: Insert user if not exists
        if status == 'none':
            db_connection = pymysql.connect(host='127.0.0.1', port=3306, user='root', password='', database='Currency', charset='utf8')
            db_cursor = db_connection.cursor()
            sql = "INSERT INTO signup(username, password, contact_no, email_id, address) VALUES(%s, %s, %s, %s, %s)"
            db_cursor.execute(sql, (username, password, contact, email, address))
            db_connection.commit()
            if db_cursor.rowcount == 1:
                status = 'Signup Process Completed'
            db_cursor.close()
            db_connection.close()

        context = {'data': status}
        return render(request, 'Signup.html', context)

def getDefaultValue(username):
    output = ""
    con = pymysql.connect(host='127.0.0.1', port=3306, user='root', password='', database='Currency', charset='utf8')
    with con:
        cur = con.cursor()
        cur.execute("SELECT source_currency, dest_currency FROM defaultCurrency WHERE username=%s", (username,))
        row = cur.fetchone()
        if row:
            src, dest = row
            try:
                rate = cr.get_rate(src, dest)
                output = f"{src} Todays Current Rate = {round(rate, 4)} with Destination {dest}"
            except Exception:
                output = f"Sorry, given source {src} currency is not ready"
    return output

def UserLoginAction(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        option = False
        con = pymysql.connect(host='127.0.0.1', port=3306, user='root', password='', database='Currency', charset='utf8')
        with con:
            cur = con.cursor()
            cur.execute("SELECT username, password FROM signup WHERE username=%s AND password=%s", (username, password))
            row = cur.fetchone()
            if row:
                option = True

        if option:
            request.session['uname'] = username
            output = getDefaultValue(username)
            context = {'data': f'welcome {username}<br/>{output}<br/><br/><br/><br/>'}
            return render(request, 'UserScreen.html', context)
        else:
            context = {'data': 'Invalid login details'}
            return render(request, 'UserLogin.html', context)

def DefaultCurrency(request):
    if request.method == 'GET':
        return render(request, 'DefaultCurrency.html')

def LiveCurrency(request):
    if request.method == 'GET':
        return render(request, 'LiveCurrency.html')

def get_rate_from_ecb_xml(source, dest, xml_path):
    tree = ET.parse(xml_path)
    root = tree.getroot()
    namespace = {
        'gesmes': 'http://www.gesmes.org/xml/2002-08-01',
        'eurofxref': 'http://www.ecb.int/vocabulary/2002-08-01/eurofxref'
    }
    cube_root = root.find('.//eurofxref:Cube/eurofxref:Cube', namespace)

    rates = {'EUR': 1.0}  # ECB uses EUR as base

    for cube in cube_root.findall('eurofxref:Cube', namespace):
        currency = cube.attrib['currency']
        rate = float(cube.attrib['rate'])
        rates[currency] = rate

    if source not in rates or dest not in rates:
        raise ValueError(f"Rates not available for {source} or {dest}")

    rate = rates[dest] / rates[source]
    return rate

def LiveCurrencyAction(request):
    if request.method == 'POST':
        uname = request.session.get('uname', 'Anonymous')
        source = request.POST.get('t1', '').upper()
        dest = request.POST.get('t2', '').upper()
        roundof = request.POST.get('t3', '2')
        amount = request.POST.get('t4', '0')
        output = ""
        status = 0
        now = datetime.now()
        dt_string = now.strftime("%d/%m/%Y %H:%M:%S")

        try:
            amount = float(amount)
            round_digits = int(roundof)
        except Exception:
            status = 1
            output = "You entered an invalid amount or rounding value."

        if status == 0:
            try:
                xml_path = r"eurofxref-daily.xml"
                rate = get_rate_from_ecb_xml(source, dest, xml_path)
                total_amount = rate * amount
                output = f"{source} Rate = {rate}<br/>Total after conversion: {round(total_amount, round_digits)}"

                # Save to DB
                db_connection = pymysql.connect(
                    host='127.0.0.1',
                    port=3306,
                    user='root',
                    password='',
                    database='Currency',
                    charset='utf8'
                )
                with db_connection:
                    with db_connection.cursor() as db_cursor:
                        query = """INSERT INTO conversions(username, source_currency, dest_currency,
                                   amount, rate, receive_amount, check_date) 
                                   VALUES(%s, %s, %s, %s, %s, %s, %s)"""
                        db_cursor.execute(query, (uname, source, dest, amount, rate, round(total_amount, round_digits), dt_string))
                        db_connection.commit()
            except ValueError as ve:
                output = f"Conversion error: {ve}"
            except Exception as e:
                output = f"An error occurred during conversion: {str(e)}"

        context = {'data': output + "<br/><br/>"}
        return render(request, 'LiveCurrency.html', context)
import pymysql

def DefaultCurrencyAction(request):
    if request.method == 'POST':
        uname = request.session.get('uname', 'Anonymous')
        source = request.POST.get('t1')
        dest = request.POST.get('t2')

        output = "Unable to set default currency"

        con = pymysql.connect(host='127.0.0.1', port=3306, user='root', password='', database='Currency', charset='utf8')
        try:
            with con.cursor() as cur:
                cur.execute("SELECT * FROM defaultCurrency WHERE username=%s", (uname,))
                row = cur.fetchone()
                if row:
                    # Update
                    cur.execute(
                        "UPDATE defaultCurrency SET source_currency=%s, dest_currency=%s WHERE username=%s",
                        (source, dest, uname)
                    )
                else:
                    # Insert
                    cur.execute(
                        "INSERT INTO defaultCurrency(username, source_currency, dest_currency) VALUES(%s, %s, %s)",
                        (uname, source, dest)
                    )
            con.commit()
            output = f"Default currency set to {source} & {dest}"
        finally:
            con.close()

        context = {'data': output + "<br/><br/><br/><br/><br/>"}
        return render(request, 'UserScreen.html', context)

def ViewPast(request):
    if request.method == 'GET':
        uname = request.session.get('uname', 'Anonymous')
        output = '''<table border=1>
            <tr>
                <th>Username</th>
                <th>Source Currency</th>
                <th>Destination Currency</th>
                <th>Converted Amount</th>
                <th>Rate</th>
                <th>Total Received Amount</th>
                <th>Conversion Date</th>
            </tr>'''

        con = pymysql.connect(host='127.0.0.1', port=3306, user='root', password='', database='Currency', charset='utf8')
        with con:
            cur = con.cursor()
            cur.execute("SELECT * FROM conversions WHERE username=%s", (uname,))
            rows = cur.fetchall()
            for row in rows:
                output += f'''
                    <tr>
                        <td>{row[0]}</td>
                        <td>{row[1]}</td>
                        <td>{row[2]}</td>
                        <td>{row[3]}</td>
                        <td>{row[4]}</td>
                        <td>{row[5]}</td>
                        <td>{row[6]}</td>
                    </tr>'''

        output += "</table><br/><br/><br/>"
        context = {'data': output}
        return render(request, 'UserScreen.html', context)
