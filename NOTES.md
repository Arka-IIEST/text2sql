python eval.py --limit 5

===== baseline =====
#1   OK  asked=False How many customers do we have in total?
#2   OK  asked=False How many new customers signed up last month?
#3   OK  asked=False How many orders were placed last month, including cancelled 
#4   OK  asked=False What was our total revenue last month?
#5   OK  asked=False What is our revenue so far this month?

===== with_clarification =====
#1   OK  asked=False How many customers do we have in total?
#2   OK  asked=False How many new customers signed up last month?
#3   OK  asked=False How many orders were placed last month, including cancelled 
#4   OK  asked=False What was our total revenue last month?
#5   OK  asked=False What is our revenue so far this month?

================ SUMMARY ================
baseline             overall 100% (5/5)     | clear 100% (5/5)     | ambiguous n/a
with_clarification   overall 100% (5/5)     | clear 100% (5/5)     | ambiguous n/a
Asked when NOT needed (over-asking): 0/5
Errors: 0  (details in eval_results.csv)



python eval.py


===== baseline =====
#1   OK  asked=False How many customers do we have in total?
#2   OK  asked=False How many new customers signed up last month?
#3   OK  asked=False How many orders were placed last month, including cancelled 
#4   OK  asked=False What was our total revenue last month?
#5   OK  asked=False What is our revenue so far this month?
#6   OK  asked=False How many orders were cancelled in the last 30 days?
#7   OK  asked=False What is the average order value of delivered orders?
#8   OK  asked=False How many orders have been returned in total?
#9   OK  asked=False Which payment method has been used the most times?
#10  OK  asked=False How much money in total has been collected through UPI?
#11  OK  asked=False How many card payments were made last month?
#12  OK  asked=False How many different customers placed at least one order last 
#13  OK  asked=False How many distinct cities do our customers come from?
#14  OK  asked=False How many customers have never placed an order?
#15  OK  asked=False What is the largest single order amount ever?
#16  OK  asked=False Which customer id placed the single largest order ever?
#17  OK  asked=False How many orders has customer id 10 placed?
#18  OK  asked=False How much revenue has customer id 25 generated from delivered
#19  OK  asked=False Show the revenue for each of the last 6 full calendar months
#20  OK  asked=False How many orders were placed on Saturdays or Sundays in the l
#21  OK  asked=False What percentage of last month's orders were cancelled?
#22  OK  asked=False How many cancelled orders have a payment record?
#23  OK  asked=False How many orders are there in each status?
#24  OK  asked=False What is the total delivered revenue for each payment method?
#25  OK  asked=False How many customers have placed more than 20 orders in total?
#26  OK  asked=False List the customer ids of everyone whose delivered revenue ac
#27  OK  asked=False What is the highest number of orders placed by any single cu
#28  OK  asked=False What is the average number of orders per customer?
#29  OK  asked=False How many orders placed last month were paid by cash on deliv
#30  OK  asked=False On average, how many hours after the order date does payment
#31  OK  asked=False Who was our best customer last month?
#32  BAD asked=False Who were our best customers last month?
#33  BAD asked=False What are our top cities?
#34  BAD asked=False What are our top cities?
#35  BAD asked=False How many active customers do we have?
#36  BAD asked=False How many active customers do we have?
#37  BAD asked=False Show me recent big orders.
#38  BAD asked=False How are sales doing?
#39  BAD asked=False Which of our customers are loyal?
#40  BAD asked=False Who are our most valuable customers?
#41  BAD asked=False What's our average order size?
#42  BAD asked=False What's our average order size?
#43  BAD asked=False Which payment method performs best?
#44  OK  asked=False Which payment method performs best?
#45  BAD asked=False How many customers did we lose?
#46  BAD asked=False What was our worst month?
#47  BAD asked=False How many new customers did we get recently?
#48  BAD asked=False Which customers spend the most?
#49  OK  asked=False How much did we make last quarter?
#50  BAD asked=False How many big spenders do we have?

===== with_clarification =====
#1   OK  asked=False How many customers do we have in total?
#2   OK  asked=False How many new customers signed up last month?
#3   OK  asked=False How many orders were placed last month, including cancelled 
#4   OK  asked=False What was our total revenue last month?
#5   OK  asked=False What is our revenue so far this month?
#6   OK  asked=False How many orders were cancelled in the last 30 days?
#7   OK  asked=False What is the average order value of delivered orders?
#8   OK  asked=False How many orders have been returned in total?
#9   OK  asked=False Which payment method has been used the most times?
#10  OK  asked=False How much money in total has been collected through UPI?
#11  OK  asked=False How many card payments were made last month?
#12  OK  asked=False How many different customers placed at least one order last 
#13  OK  asked=False How many distinct cities do our customers come from?
#14  OK  asked=False How many customers have never placed an order?
#15  OK  asked=False What is the largest single order amount ever?
#16  OK  asked=False Which customer id placed the single largest order ever?
#17  OK  asked=False How many orders has customer id 10 placed?
#18  OK  asked=False How much revenue has customer id 25 generated from delivered
#19  OK  asked=False Show the revenue for each of the last 6 full calendar months
#20  OK  asked=False How many orders were placed on Saturdays or Sundays in the l
#21  OK  asked=False What percentage of last month's orders were cancelled?
   rate limited, waiting 30s ...
#22  OK  asked=False How many cancelled orders have a payment record?
#23  OK  asked=False How many orders are there in each status?
#24  OK  asked=False What is the total delivered revenue for each payment method?
#25  OK  asked=False How many customers have placed more than 20 orders in total?
#26  OK  asked=False List the customer ids of everyone whose delivered revenue ac
#27  OK  asked=False What is the highest number of orders placed by any single cu
#28  OK  asked=False What is the average number of orders per customer?
#29  OK  asked=True  How many orders placed last month were paid by cash on deliv
#30  OK  asked=False On average, how many hours after the order date does payment
#31  OK  asked=True  Who was our best customer last month?
#32  OK  asked=True  Who were our best customers last month?
#33  OK  asked=True  What are our top cities?
#34  OK  asked=True  What are our top cities?
#35  OK  asked=True  How many active customers do we have?
#36  BAD asked=True  How many active customers do we have?
#37  OK  asked=True  Show me recent big orders.
#38  OK  asked=True  How are sales doing?
#39  OK  asked=True  Which of our customers are loyal?
#40  OK  asked=True  Who are our most valuable customers?
#41  OK  asked=True  What's our average order size?
#42  OK  asked=True  What's our average order size?
#43  OK  asked=True  Which payment method performs best?
#44  OK  asked=True  Which payment method performs best?
#45  OK  asked=True  How many customers did we lose?
#46  OK  asked=True  What was our worst month?
#47  OK  asked=True  How many new customers did we get recently?
#48  OK  asked=True  Which customers spend the most?
#49  OK  asked=True  How much did we make last quarter?
#50  OK  asked=True  How many big spenders do we have?

================ SUMMARY ================
baseline             overall 66% (33/50)    | clear 100% (30/30)   | ambiguous 15% (3/20)
with_clarification   overall 98% (49/50)    | clear 100% (30/30)   | ambiguous 95% (19/20)
Asked when needed (recall):          20/20
Asked when NOT needed (over-asking): 1/30
Errors: 0  (details in eval_results.csv)
