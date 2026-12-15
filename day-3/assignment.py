course_info=("python programming" , "cs101")
leader_boards=[("student", 0)]
def avg(listss):
    count =0
    comb=0
    for li in listss:
        comb+=li
        count+=1
    return comb/count
def top_performer(name,score):
    for j in leader_boards:
        if j[1] < score:
            leader_boards.remove(j)
            leader_boards.append((name,score))
            break








students={
    "deepu": [85,89,95],
    "farooq": [87,89,86],
    "ashok": [90,92,88]
}
course_name , course_code = course_info
print(f"course name : {course_name}({course_code})")
students.update({"mahesh ": [97,56,45]})
students["farooq"][1] = 96
print(list(students.items()))

for stu in students.keys():
    avgs=avg(students[stu])
    print(f"{stu} Avarage score {avgs}")
    top_performer(stu,avgs)

print(f"Top performer is {leader_boards[0][0]} with score {leader_boards[0][1]}")

