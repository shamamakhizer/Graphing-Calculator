##################################      INPUT FUNCTIONS         #######################################
allowed_types = {int, float}
points={}
import math
import matplotlib.pyplot as plt
 
GRID_SIZE = 81 
AXIS_MIN = -10 # range for both x and y
AXIS_MAX = 10
JUMP_LIMIT = 55 # bigger row jump = break 
SYMBOLS = {"empty": " ", "axis": "+", "point": "*", "gap": ":"}
COLORS = { # (white,black, red,grey)
     " ": (1.0, 1.0, 1.0),        
    "+": (0.0, 0.0, 0.0), 
    "*": (1.0, 0.0, 0.0),
    ":": (0.6, 0.6, 0.6),} 



def validate_input(inp,graphtype):
    inp=inp.strip()
    valid=True
    close=0
    open=0
    paranth=["(",")"]
    decm=False
    decim="."
    var="x"
    operators=["+","-","*","^","/"]
    if " " not in inp: 
        for i in range(len(inp)):
                if inp[i] in operators or inp[i] in paranth:
                    decm=False                           #decimal flag is reinitialised for the new number
                if inp[i] in operators :
                    if i==len(inp)-1 or (i==0 and inp[i]!="-" ): #checking for operator as first or last character
                        return 6                                 #excpet for "-" sign at the beginning
                    else:
                        if inp[i]=="*" or inp[i]=="/" or inp[i]=="^":
                            if inp[i+1]!="(":            #ensuring proper parenthesization
                                return 7
                        #check for only numerical character or variable before and after operator
                        elif not inp[i-1].isdigit() and inp[i-1] != var and inp[i-1] not in paranth:
                            return 8
                        elif not inp[i+1].isdigit() and  inp[i+1] != var and inp[i+1] not in paranth:
                            return 8
                elif inp[i] == decim and decm:
                    #checking fro multiple decimal points within one number
                    return 3
                elif inp[i] == decim and not decm:
                    decm=True
                else:
                    if not inp[i].isdigit() and inp[i] not in paranth and inp[i] !=var:
                        return 4            #checking for alphabets other than x or different
                                            # non-alphanumeric characters other than "(" or ")"  

        for a in inp: #checking for correctly opened and closed brackets
            if a == ")":
                close += 1
            elif a == "(":
                open +=1
            if close > open:
                return 5
    else:
        return 1
    return valid


def get_error(n):
    message = ''
    if n == 1:
        message = 'There must be no spaces in the password!'
        return message
    if n == 3:
        message = 'Multiple decimal points within one number!.'
        return message
    if n == 4:
        message = 'Invalid characters in equation!'
        return message
    if n == 5:
        message = 'All open paranthesis should be closed!'
        return message
    if n == 6:
        message = 'Operator(except for "-") cannot be first or last character!'
        return message
    if n == 7:
        message = 'Add paranthesis after "*,/,^" operators!'
        return message
    if n == 8:
        message = 'There should be only numerical characters or variable before and after operator!'
        return message

    
def clean_graphtype(graphtype):
    i=0
    ret_graphtype=""
    while i < len(graphtype):
        if graphtype[i]!=" " and graphtype[i].isalpha(): #ignoring any spaces or 
            ret_graphtype+=graphtype[i]                 #non-alphabetic characters in between
        i+=1
    return ret_graphtype

def validate_iterative_parameters(N,x0):
    for i in N:
        if not i.isdigit():
            return "Number of iterations must be an integer"
    for i in x0:
        if not i.isdigit() and i!=".":
            return "x0 can only be an integer or float"
    return True

def take_input(graphtype):
    if "iterative" in graphtype:
        equation=input("Enter an iterative equation without any spaces:\n")
        x0=input("Enter value of x0:\n")
        N=input("Enter number of iterations\n")

        ret=validate_input(equation,graphtype)

        while type(ret)!=bool or type(validate_iterative_parameters(N,x0))!=bool :
            if type(ret)!=bool:
                print()
                print(get_error(ret))
            if  type(validate_iterative_parameters(N,x0))!=bool:
                print(validate_iterative_parameters(N,x0))
            equation=input("Enter a valid iterative equation:\n")
            x0=input("Enter value of x0:\n")
            N=input("Enter number of iterations\n")
            ret=validate_input(equation,graphtype)
        return equation,int(N),x0
    
    elif "algebraic" in graphtype:
        equation=input("Enter an algebraic equation without any spaces:\n")
        ret=validate_input(equation,graphtype)
        while type(ret)!=bool:
            print()
            if type(ret)==int:
                print(get_error(ret))
            equation=input("Enter a valid algebraic equation:\n")
        return equation 
    else:
        main()

def parse(eq):
    # converting terms like 4x, 3(x+4), (a)(b) into 4*(x), 3*(x+4), (a)*(b)
    changed=False
    par=False
    new=""
    for i in range(len(eq)):
        if i!=0 and eq[i]=="x" and eq[i-1].isdigit():
            changed=True
            par=True
            new+="*("
        elif i!=len(eq)-1 and (eq[i]=="x" or eq[i].isdigit() or eq[i]==")") and eq[i+1]=="(":
            changed=True
            new+=eq[i]
            new+="*"
            continue
        if par:
            new+=eq[i]+")"
            par=False
        else:
            new+=eq[i]
    if not changed:
        return eq,changed
    else:
        return new,changed

#####################################       SOULTION           ######################################


def iterative(points,eq,N, x_0):
    if N == 0:
        value = post_fix_solve(eq.replace("x",x_0))
        if type(value)==float:
            points[N]=round(value,3)
        elif value=="!":      #indication of overflow error
            points[N]=value
            return None
        else:
            points[N]=value
        return value
    else:
        val=iterative(points,eq,N-1,x_0)
        if val =="!" or val== None:
            points[N]="!"
            return None
        value= post_fix_solve(eq.replace("x", str(val)))  #replacing x with value received from previous function 
        if type(value)==float:
            points[N]=round(value,3)
        else:
            points[N]=value
        return value

   
def fill_points(points,start,stop):
    #fills x-coordinates as keys
    if start<=stop:
        points[start]=0
        fill_points(points,start+0.5,stop)
    return points

# def infix_to_postfix(eq):
#     num=[]
#     op=[]
#     final_str=""
#     i=0
#     n=""
#     operators=["+","-","*","^","/"]
#     while i < len(eq):
#         if eq[i]== ")" :
#             if len(op)!=0  and op[-1]=="(":
#                 op.pop()
#             while len(op)!=0 and op[-1]!="(":
#                 final_str+=op.pop()
#                 final_str+=" "
#             if len(op)!=0 and op[-1]=="(":
#                 op.pop()
#         elif eq[i]=="-" and (i==0 or eq[i-1]=="("):
#             n+="-"
#         elif eq[i].isdigit() or eq[i]=="x" or eq[i]==".":
#             v=i
#             while  v<len(eq) and (eq[v].isdigit() or eq[v]=="." or eq[v]=="x"):
#                 n+=eq[v]
#                 v+=1
#             if v== len(eq) or (eq[v] in operators or eq[v]==")" or eq[v]=="(") :
#                 num.append(n)
#                 n=""
#                 while len(num)!=0:
#                     final_str+=num.pop(0)
#                     final_str+=" "
#                 i=v
#                 continue
#         elif eq[i] in operators or eq[i] =="(":
#             op.append(eq[i])
#         i+=1
#     while len(op)!=0:
#         if op[-1]=="(":
#             op.pop()
#         final_str+=op.pop()
#         final_str+=" "
#     return final_str

def infixToPostfix(exp):
    stack = []
    postfix = ""
    topPtr = -1
    operators = "+-*/^()"
    ptr=0
    while ptr<len(exp):
        ch = exp[ptr]
        if ch not in operators:  # If the current character is operand, append to postfix 
            postfix += ch
        else:
            if exp[ptr]=="-" and (ptr==0 or (ptr!=0 and (exp[ptr-1]=="(" or  exp[ptr-1] in operators[0:5]))):
                postfix+=ch
            else:
                postfix+=" "
                if topPtr==-1:  # If the stack is empty, push any current operator into the stack
                    stack.append(ch)
                    topPtr += 1
                else:
                    if ch=="(": #push open bracket into the stack
                        stack.append(ch)
                        topPtr += 1
                    elif ch==")":
                        while topPtr>=0 and stack[topPtr]!="(":
                            postfix += stack.pop()
                            postfix += " "
                            topPtr -= 1
                        if stack[topPtr]=="(":
                            stack.pop()
                            topPtr -= 1
                    else:
                        if stack[topPtr] == "(" or precedence(stack[topPtr])<precedence(ch):
                            stack.append(ch)
                            topPtr += 1
                        elif precedence(stack[topPtr]) == precedence(ch):
                            postfix += stack.pop()
                            postfix += " "
                            topPtr -= 1
                            stack.append(ch)
                            topPtr += 1
                        elif precedence(stack[topPtr]) > precedence(ch):
                            postfix += stack.pop()
                            postfix += " "
                            topPtr -= 1
                            ptr = ptr - 1
        ptr += 1
    while topPtr>=0:
        postfix += " "
        postfix += stack.pop()
        postfix += " "
        topPtr -= 1
    return postfix.strip()

# Function to find the precedence of binary operators in the infix expression
def precedence(ch):
    if ch=="^":
        return 3
    elif ch=="*" or ch=="/":
        return 2
    elif ch=="+" or ch=="-":
        return 1
    return 0

def post_fix_solve(eq):
    lst=eq.split()
    stack=[]
    for ch in lst:
        if ch == "!" or "!" in stack:
            stack.append("!")
            return "!"
        if ch=='+':
            num1 = stack.pop()
            num2 = stack.pop()
            stack.append(num1+num2)
        elif ch=='-':
            num1 = stack.pop()
            num2 = stack.pop()
            stack.append(num2-num1)
        elif ch=='*':
            try:
                num1 = stack.pop()
                num2 = stack.pop()
                stack.append(num2*num1)
            except:
                OverflowError
                return "!"
        elif ch=='/':
            num1 = stack.pop()
            num2 = stack.pop()
            if num1!=0:                  #no division by 0
                stack.append(num2/num1)
            else:
                stack.append("!")
        elif ch=='^':
            try:
                num1 = stack.pop()
                num2 = stack.pop()
                if num1==0 and num2==0:
                    stack.append("!")       #indeterminate form ignored (0**0)
                else:
                    stack.append(num2**num1)
            except:
                OverflowError
                return "!"
        else:
            stack.append(eval(ch))
    return stack[0]

def algebraic(eq,points):
    points=fill_points(points,-10,10)  #fills x-coordinates
    eq=infixToPostfix(eq)
    for k in points:
        points[k]=post_fix_solve(eq.replace("x",str(k)))

#################################### POINTS TO GRAPH ######################################
def is_valid_number(value):
    # Return True if value is a real, finite number
    if not isinstance(value, (int, float)):
        return False
    try:
        return not (math.isnan(value) or math.isinf(value))
    except OverflowError: # edge case: integer too big for float
        return False

def scale_to_index(value):
    # Scale a value in [AXIS_MIN, AXIS_MAX] to a grid index.
    span = AXIS_MAX - AXIS_MIN
    return round((value - AXIS_MIN) / span * (GRID_SIZE - 1))

def to_pixel(x, y):
    # Convert (x, y) to (row, col), or None if outside the grid
    col = scale_to_index(x) # x decides the column
    row = GRID_SIZE - 1 - scale_to_index(y) # rows count downward
    
    # edge case: only keep pixels that fit inside the grid
    if 0 <= row < GRID_SIZE and 0 <= col < GRID_SIZE:
        return row, col
    return None
def add_break(pixels):
    # Add a None marker so the line is not joined across a gap.
    if pixels and pixels[-1] is not None:
        pixels.append(None)
 
 
def points_to_pixels(points):
    # Return (pixels, gap_columns) from the {x: y} dictionary.
 
    # A None inside pixels marks a break in the line (discontinuity).
    # gap_columns lists the columns where y is undefined.

    pixels = []
    gap_columns = []
    valid_x = [x for x in points if is_valid_number(x)]
    for x in sorted(valid_x):
        y = points[x]
        col = scale_to_index(x)
        if not 0 <= col < GRID_SIZE: # x is off the grid
            add_break(pixels)
            continue
        if not is_valid_number(y): # undefined: 1/0, nan, infinity
            gap_columns.append(col)
            add_break(pixels)
            continue
        pixel = to_pixel(x, y)
        if pixel is None: # y is off the grid
            add_break(pixels)
            continue
        if pixels and pixels[-1] is not None: # check for a big jump
            if abs(pixel[0] - pixels[-1][0]) > JUMP_LIMIT:
                add_break(pixels)
        pixels.append(pixel)
    return pixels, gap_columns

def build_grid():
    # Create a GRID_SIZE x GRID_SIZE grid of empty cells
    grid = []
    for i in range(GRID_SIZE):
        row = []
        for j in range(GRID_SIZE):
            row.append(SYMBOLS["empty"])
        grid.append(row)
    return grid

def draw_axes(grid):
# Draw the x and y axes through (0, 0) using nested loops.
    axis_row=GRID_SIZE//2
    axis_col=GRID_SIZE//2
    for row in range(GRID_SIZE):
        for col in range(GRID_SIZE):
            if row == axis_row or col == axis_col:
                grid[row][col] = SYMBOLS["axis"]

def mark_gaps(grid, gap_columns):
    # Mark columns where the function is undefined with ':'
    for col in gap_columns:
        for row in range(GRID_SIZE):
            if grid[row][col] == SYMBOLS["empty"]: # keep the axes
                grid[row][col] = SYMBOLS["gap"]

def draw_line(grid, start, end):
    """Fill the cells between two (row, col) pixels."""
    steps = max(abs(end[0] - start[0]), abs(end[1] - start[1]))
    for i in range(steps + 1):
        fraction = i / steps if steps else 0
        row = round(start[0] + (end[0] - start[0]) * fraction)
        col = round(start[1] + (end[1] - start[1]) * fraction)
        grid[row][col] = SYMBOLS["point"]


def set_pixels(grid, pixels, connect=False):
    """Mark each stored pixel; optionally join neighbours with a line."""
    previous = None
    for pixel in pixels:
        if pixel is None:                       # break: start a new line
            previous = None
            continue
        if connect and previous is not None:
            draw_line(grid, previous, pixel)
        else:
            grid[pixel[0]][pixel[1]] = SYMBOLS["point"]
        previous = pixel


def grid_to_colors(grid):
    """Turn the grid of symbols into a grid of colours."""
    colors = []
    for row in grid:
        color_row = []
        for symbol in row:
            color_row.append(COLORS[symbol])
        colors.append(color_row)
    return colors


def paint_graph(grid, title):
    """Paint the finished grid on screen with matplotlib."""
    half = (AXIS_MAX - AXIS_MIN) / (GRID_SIZE - 1) / 2
    low, high = AXIS_MIN - half, AXIS_MAX + half
    plt.imshow(grid_to_colors(grid), extent=(low, high, low, high),interpolation="nearest")
    plt.title(title)
    plt.show()


def graph_points(points, title="Graph", connect=False):
    """Full pipeline: dictionary -> pixels -> grid -> painted graph."""
    pixels, gap_columns = points_to_pixels(points)
    grid = build_grid()
    draw_axes(grid)
    mark_gaps(grid, gap_columns)        # axes first, gaps, then the curve
    set_pixels(grid, pixels, connect)
    paint_graph(grid, title)


def print_points(points):
    """Print the calculated points as a list, one per line."""
    if not points:                              # edge case: nothing to print
        print("No points to show.")
        return
    for x, y in points.items():
        if is_valid_number(y):
            print(f"({x}, {y})")
        else:
            print(f"({x}, undefined)")          # discontinuity


########################################          MAIN           ##########################################
def main():
    entry=""
    graphtype=input("Which function do you want to graph:"  
                "\nIterative function" 
                "\nRegular algebraic function\n") #input of choice of graph
    graphtype=clean_graphtype(graphtype.strip().lower())

    if graphtype[0:len("iterative")]=="iterative":
        eq,N,x_0=take_input(graphtype)
        eq,changed=parse(eq)
        while changed:
          eq,changed=parse(eq)  
                #pass to itr
        iterative(points,infixToPostfix(eq),N-1,x_0)
        i=1
        for k in points:
            print("iteration number:",i,"    N =",k,",  ",f"{points[k]}")
            i+=1
        graph_points(points, "Iterative: x -> " + eq, connect=False)  #grpah points

    elif "algebraic" in graphtype:
        eq,changed=parse(take_input(graphtype))
        while changed:
            eq,changed=parse(eq) 
            #pass to func
        algebraic(eq,points)
        print_points(points)                                #print points
        graph_points(points, "y = " + eq, connect=True)
    else:
        #repeated input on invalid graph type
        main()
    while entry!="1" or entry!="0":
        entry=input("\nEnter 1 to graph another equation\nEnter 0 to exit\n")
        if entry=="1":
            entry=""
            main()
        elif entry=="0":
            return
main()
#only x
#decimal multiple case
#test itr funcs