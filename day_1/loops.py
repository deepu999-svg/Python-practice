i=0
for x in range(1 ,101):
    i=i+x
print("total is :",i)

password="python123"
tries=4
while True:
    user=input("enter the password")
    if user==password:
        print("aaccess granted")
        break
    if tries==0:
        print("maximum attempts reached account locked")
        break

    else:
        print("retry")
        print("tries left:",tries)
        tries=tries-1