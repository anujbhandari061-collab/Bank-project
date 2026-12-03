import json
import random 
import string

class Bank:
    database = "data.json"
    data = []

    # with open("data.json", "r") as fs:
    #     data = json.loads(fs.read())
    try:
        with open(database, "r", encoding="utf-8-sig") as fs:
            data = json.loads(fs.read())
    except (FileNotFoundError, json.JSONDecodeError):
        data = []
    
    @classmethod
    def __update(cls):
        with open(cls.database, "w") as fs:
            fs.write(json.dumps(Bank.data))

    @classmethod
    def __generate_account(cls):
        digit = random.choices(string.digits, k=3)
        alpha = random.choices(string.ascii_letters, k=2)
        special = random.choices("!@#$%^&*", k=1)
        all = digit + alpha + special

        random.shuffle(all)
        return "".join(all)


    def CreateAccount(self):
        info = {
            "name" : input("Enter your name: "),
            "age"  : int(input("Enter your age: ")),
            "Phone" : int(input("Enter you contact no.: ")),
            "email" : input("Enter your email id: "),
            "pin" : int(input("Enter your Pin: ")),
            "accountNo." : Bank.__generate_account(),
            "balance" : 0
        }

        if info["age"] < 18 or len(str(info["pin"])) != 4:
            print("Bank account cannot be created...")
        
        else:
            print("Bank account has beedn created successfully...")
            for key , value in info.items():
                print(f"{key} : {value}")
            Bank.data.append(info)
            Bank.__update()



    def DepositeMoney(self):
        accountno = input("Enter your account number: ")
        pin = int(input("Enter your Pin: "))

        user = [i for i in Bank.data if i["accountNo."]==accountno and i["pin"] == pin]

        if user == False:
            print("User does not exists..")
        
        else:
            amount = int(input("Enter ammount to deposit: "))
            if amount > 10000 or amount < 0:
                print("Sorry the amount is too much to deposit")

            else:
                user[0]["balance"] += amount
                Bank.__update()
                print("Amount deposited successfully..")


    def WithdrawMoney(self):
        accountno = input("Enter your account number: ")
        pin = int(input("Enter your Pin: "))

        user = [i for i in Bank.data if i["accountNo."]==accountno and i["pin"] == pin]

        if user == False:
            print("User does not exists..")
        
        else:
            amount = int(input("Enter ammount to withdraw: "))
            if user[0]["balance"] < amount:
                print("Insufficent Balance")

            else:
                user[0]["balance"] -= amount
                Bank.__update()
                print("Amount withdraw successfully..")


    def Showdetail(self):
        accountno = input("Enter your account number: ")
        pin = int(input("Enter your Pin: "))

        user = [i for i in Bank.data if i["accountNo."] == accountno and i["pin"] == pin]

        if not user:
            print("User does not exist")
        else:
            print("Your details")
            for key, value in user[0].items():
                print(f"{key}: {value}")
       


    def Deleteuser(self):
        accountno = input("Enter your account number: ")
        pin = int(input("Enter your Pin: "))

        user = [i for i in Bank.data if i["accountNo."] == accountno and i["pin"] == pin]

        if not user:
            print("User does not exist")
        else:
            check = input("Do you really want to delete your account? (Y/N): ")

            if check.lower() == "n":
                print("Bypassed")
            else:
                Bank.data.remove(user[0])
                print("User deleted successfully")
                Bank.__update()

    
    def Updatedetail(self):
            accountno = input("Enter your account number: ")
            pin = int(input("Enter your Pin: "))
    
            user=[]
    
            for i in Bank.data:
                if i["accountNo."]==accountno and i["pin"]==pin:
                    user.append(i)
    
            if user==False:
                    print("does not exist")

            else:
                print("you can not change your account number and balance")
                print("fill the details for change or leave it empty if no change")

                new_info={
                    "name":input("enter your new  name "),
                    "age":input("enter your age "),
                    "email":input("enter your email "),
                    "pin":input("enter your new pin  "),
                    "Phone":input("enter your new Phone no")
                
                }

                if new_info["name"]=="":
                    new_info["name"]==user[0]["name"]

                if new_info["age"]=="":
                    new_info["age"]==user[0]["age"]

                if new_info["email"]=="":
                    new_info["email"]==user[0]["email"]

                if new_info["pin"]=="":
                    new_info["ppin"]==user[0]["pin"]

                if new_info["Phone"]=="":
                    new_info["Phone"]==user[0]["Phone"]

                new_info["accountNo."]=user[0]["accountNo."]
                new_info["balance"]=user[0]["balance"]

                if type(new_info["age"])==str:
                    new_info["age"]=int(new_info["age"])

                if type(new_info["pin"])==str:
                    new_info["pin"]=int(new_info["pin"])

                if type(new_info["Phone"])==str:
                    new_info["Phone"]=int(new_info["Phone"])

                for i in new_info:
                    if new_info[i]==user[0][i]:
                        continue
                    else:
                        user[0][i]=new_info[i]

                Bank.__update()
                print("details updated successfuly...")
                    
                    
                    

user = Bank()

print("Press 1 for Creating new bank account")
print("Press 2 for deposting ammount in bank")
print("Press 3 for withdrawing amount")
print("Press 4 for Show details")
print("Press 5 for updating records")
print("Press 6 for deleting account")

choice = int(input("Enter your choice: "))
if choice == 1:
    user.CreateAccount()

if choice == 2:
    user.DepositeMoney()

if choice == 3:
    user.WithdrawMoney()

if choice==4:
    user.Showdetail()

if choice==5:
    user.Updatedetail()

if choice==6:
    user.Deleteuser()