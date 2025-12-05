#!/usr/bin/env python3
# #This is the shebang that tells Apache how to run the script.
#http://dcm.uhcl.edu/fa25c4333s1minorg/h6.py
from dbconfig import *
import pymysql
import warnings
warnings.filterwarnings('ignore')


import cgi 
import cgitb
cgitb.enable()


#	Establish a cursor for MySQL connection.
db = get_mysql_param()
cnx = pymysql.connect(user=db['user'], 
                      password=db['password'],
                      host=db['host'],
                      # port needed only if it is not the default number, 3306.
                      # port = int(db['port']), 
                      database=db['database'])
                              
cursor = cnx.cursor()


#	Create HTTP response header
print("Content-Type: text/html;charset=utf-8")
print()
                        

#	Create a primitive HTML starter
print ('''<html>
<head></head>
<body>
''')

form = cgi.FieldStorage()
swimmer_id = form.getfirst('swimmerId')


if swimmer_id:
    print(f"<h3>Meets and events participated by swimmer (id: {swimmer_id}):</h3>")

    detail_sql = """
        SELECT
            m.MeetId,
            m.Title,
            e.EventId,
            e.Title,
            COALESCE(p.result, 'no comment') AS Comment
        FROM Participation p
        JOIN `Event` e ON e.EventId = p.EventId
        JOIN Meet m ON m.MeetId = e.MeetId
        WHERE p.SwimmerId = %s
        ORDER BY m.MeetId, e.EventId;
    """
    cursor.execute(detail_sql, (swimmer_id,))
    rows = cursor.fetchall()

    if not rows:
        print("<p>No participation records for this swimmer.</p>")
    else:
        current_meet = None
        meet_index = 0
        print("<ol>")
        for meet_id, meet_name, event_id, event_name, comment in rows:
            if meet_id != current_meet:
                if current_meet is not None:
                    print("</ol></li>")
                meet_index += 1
                print(f"<li><strong>Meet #{meet_index} {meet_name}:</strong>")
                print("<ol>")
                current_meet = meet_id

            print(f"<li>{event_name}: {comment}</li>")

        print("</ol></li></ol>")

    print("<p><a href='h6.py'>&larr; Back to all swimmers</a></p>")

else:
    query = '''
    SELECT DISTINCT	
        CONCAT (s.FName, ' ', s.LName, '(' ,s.SwimmerId, ')') AS swimmerid,
        CONCAT (c.FName, ' ', c.LName) AS caretaker,
        COUNT(DISTINCT o.OC_ID) AS 'Number of other caretakers',
        COUNT(DISTINCT e.EventId) AS 'Number of events'
    FROM Participation AS p 
        LEFT JOIN `Event` AS e ON e.EventId = p.EventId
        LEFT JOIN Swimmer AS s ON p.SwimmerId = s.SwimmerId
        LEFT JOIN CareTaker AS c ON s.Main_CT_ID = c.CT_Id
        LEFT JOIN OtherCaretaker AS o ON s.SwimmerId = o.SwimmerId
    GROUP BY s.SwimmerId;
    '''
    cursor.execute(query)

    print("<h3>All swimmers</h3>")
    print("<table border='1'>")
    print("<tr><th>Swimmer(ID)</th><th>Primary caretaker</th><th>Number of other caretakers</th><th>Number of events</th></tr>")

    import re
    for (swimmer, caretaker, num_other, num_events) in cursor:
        match = re.search(r'\((\d+)\)', swimmer)
        if match:
            swimmerId = match.group(1)
            swimmer_link = f"<a href='h6.py?swimmerId={swimmerId}'>{swimmer}</a>"
        else:
            swimmer_link = swimmer
        print(f"<tr><td>{swimmer_link}</td><td>{caretaker}</td><td>{num_other}</td><td>{num_events}</td></tr>")
    print("</table>")
    
cursor.close()
cnx.close()


print ('''
</table>
</body>
</html>
''')
