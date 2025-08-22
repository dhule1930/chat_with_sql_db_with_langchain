import sqlite3

connection = sqlite3.connect("student.db")

cursor = connection.cursor()

table_info = """
create table STUDENT(
NAME VARCHAR(25),
CLASS VARCHAR(25), 
SECTION VARCHAR(25),
MARKS INT)

"""

cursor.execute(table_info)

cursor.execute('''INSERT INTO STUDENT VALUES('Aniket', 'Data Science', 'A', '99')''')
cursor.execute('''INSERT INTO STUDENT VALUES('Sanket', 'Computer Science', 'B', '60')''')
cursor.execute('''INSERT INTO STUDENT VALUES('Sarthak', 'Electrical', 'C', '100')''')
cursor.execute('''INSERT INTO STUDENT VALUES('Gaurav', 'Devops', 'A', '80')''')
cursor.execute('''INSERT INTO STUDENT VALUES('Sejal', 'IT', 'A', '90')''')
cursor.execute('''INSERT INTO STUDENT VALUES('Meher', 'Biotech', 'B', '35')''')
cursor.execute('''INSERT INTO STUDENT VALUES('Sakshi', 'Data Science', 'C', '57')''')
cursor.execute('''INSERT INTO STUDENT VALUES('Suhana', 'Electrical', 'B', '65')''')

print("The inserted records are :")

data = cursor.execute('''SELECT * FROM STUDENT''')
for row in data :
    print(row)

connection.commit()
connection.close()