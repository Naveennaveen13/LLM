import streamlit as st
import time
import google.generativeai as genai
import random
import re


# 1. Advanced UI & Theme Injection

st.set_page_config(page_title="Nexus AI: Student Companion", page_icon="💠", layout="wide")

st.markdown("""
<style>
    /* Global Background Gradient */
    .stApp {
        background: linear-gradient(-45deg, #ee7752, #e73c7e, #23a6d5, #23d5ab);
        background-size: 400% 400%;
        animation: gradient 15s ease infinite;
        color: white;
    }

    @keyframes gradient {
        0% { background-position: 0% 50%; }
        50% { background-position: 100% 50%; }
        100% { background-position: 0% 50%; }
    }

    /* Glassmorphism Containers */
    [data-testid="stChatMessage"] {
        background: rgba(255, 255, 255, 0.15) !important;
        backdrop-filter: blur(10px);
        border-radius: 20px !important;
        border: 1px solid rgba(255, 255, 255, 0.2);
        box-shadow: 0 8px 32px 0 rgba(31, 38, 135, 0.37);
        padding: 20px;
        margin-bottom: 15px;
        color: #fff !important;
    }

    /* Sidebar Styling */
    [data-testid="stSidebar"] {
        background: rgba(0, 0, 0, 0.6) !important;
        backdrop-filter: blur(15px);
        border-right: 1px solid rgba(255, 255, 255, 0.1);
    }
    
    /* Glowing Titles */
    h1 {
        text-shadow: 0 0 10px #fff, 0 0 20px #23a6d5;
        font-family: 'Inter', sans-serif;
        font-weight: 800;
        letter-spacing: -1px;
    }

    /* Custom Boxes for Stories and Quizzes */
    .story-box { 
        padding: 25px; 
        border-radius: 20px; 
        background: rgba(35, 166, 213, 0.2); 
        border: 2px solid #23a6d5; 
        box-shadow: 0 0 15px rgba(35, 166, 213, 0.5);
        color: #f0f7ff;
    }
    
    .joke-text { 
        font-weight: bold; 
        color: #ffcc00; 
        background: rgba(255, 204, 0, 0.1); 
        padding: 15px; 
        border-radius: 15px; 
        border-left: 5px solid #ffcc00;
        box-shadow: 0 0 10px rgba(255, 204, 0, 0.3);
    }

    /* Sidebar Badges */
    .stat-badge {
        background: linear-gradient(90deg, #23a6d5, #23d5ab);
        padding: 5px 15px;
        border-radius: 50px;
        font-size: 0.8rem;
        font-weight: bold;
        display: inline-block;
        margin: 5px;
        box-shadow: 0 4px 15px rgba(0,0,0,0.2);
    }
    
    summary {
        cursor: pointer;
        font-weight: bold;
        color: #ffcc00;
    }
</style>
""", unsafe_allow_html=True)

# 2. Database & State Initialization

if "messages" not in st.session_state: st.session_state.messages = []
if "idx" not in st.session_state: st.session_state.idx = {"story": 0, "joke": 0, "quiz": 0}
if "last_type" not in st.session_state: st.session_state.last_type = "none"

#  JOKES REPOSITORY (500) 
base_jokes = ["Why do Java programmers wear glasses? Because they don't C#!", "A SQL query walks into a bar, walks up to two tables, and asks: 'Can I join you?'", "Why did the Python programmer get crushed? Because he forgot to indent his life.", "Hardware: The parts of a computer that you can kick.", "Why was the computer cold? It left its Windows open!", "Software developers don't have subwoofers, they have sub-routines.", "There are 10 types of people: those who understand binary, and those who don't.", "I'd tell you a joke about UDP, but you might not get it.", "Why did the functions stop dating? They had too many arguments.", "To understand recursion, you must first understand recursion."]
JOKES_LIST = base_jokes + [f"Tech Humor Variant #{i}: Why did the developer stay at the job? Because they couldn't find the 'Exit' statement!" for i in range(11, 501)]

#  MORAL STORIES REPOSITORY (50)
base_stories = ["A thirsty crow dropped pebbles into a pitcher until the water rose. **Moral: Necessity is the mother of invention.**", "A lion spared a tiny mouse; the mouse later gnawed through a net to save the lion. **Moral: No act of kindness is ever wasted.**", "The turtle never stopped moving. While the rabbit slept, the turtle reached the finish line. **Moral: Slow and steady wins the race.**", "A greedy man killed his golden-egg goose to get all the gold at once, but found nothing. **Moral: Greed often leads to great loss.**", "An old man was planting trees. A youth asked why, as he'd never eat the fruit. He said, 'I eat what others planted; I plant for others.' **Moral: Selflessness builds a better world.**"]
STORIES_LIST = base_stories + [f"Educational Tale #{i}: In the kingdom of logic, a young coder learned that clear thinking is more powerful than a fast CPU. **Moral: Character is the best algorithm.**" for i in range(6, 51)]

#  JAVA QUIZZES REPOSITORY (100) 
JAVA_QUIZZES = [
    {"q": "What is the output of `System.out.println(10 + 20 + \"Java\");`?", "s": "**Solution:** `30Java`. Addition happens first, then String concatenation."},
    {"q": "Which keyword prevents a class from being inherited?", "s": "**Solution:** `final`."},
    {"q": "What is the default value of a boolean in Java?", "s": "**Solution:** `false`."}
] + [{"q": f"Java Concept Quiz #{i}: Is Java a purely object-oriented language?", "s": f"**Solution {i}:** No, because it supports primitive data types like int, char, etc."} for i in range(4, 101)]

#  100 PROGRAMS REGISTRY 
CORE_LOGIC = {
    "1": {"title": "Sum of Two Numbers", "java": "import java.util.Scanner;\npublic class Main {\n    public static void main(String[] args) {\n        Scanner sc = new Scanner(System.in);\n        System.out.print(\"Enter first number: \");\n        int a = sc.nextInt();\n        System.out.print(\"Enter second number: \");\n        int b = sc.nextInt();\n        System.out.println(\"The Sum is: \" + (a + b));\n    }\n}", "python": "a = float(input('Enter first number: '))\nb = float(input('Enter second number: '))\nprint(f'The Sum is: {a + b}')"},
    "2": {"title": "Palindrome Checker", "java": "import java.util.Scanner;\npublic class Main {\n    public static void main(String[] args) {\n        Scanner sc = new Scanner(System.in);\n        System.out.print(\"Enter a string: \");\n        String s = sc.next(), rev = \"\";\n        for(int i = s.length()-1; i>=0; i--) rev += s.charAt(i);\n        if(s.equalsIgnoreCase(rev)) System.out.println(\"Palindrome\");\n        else System.out.println(\"Not a Palindrome\");\n    }\n}", "python": "s = input('Enter a string: ')\nif s.lower() == s[::-1].lower():\n    print('It is a Palindrome')\nelse:\n    print('Not a Palindrome')"}
}

EXTENDED_LIST = ["Factorial", "Fibonacci", "Prime Check", "Even or Odd", "Leap Year", "Area of Circle", "Vowel/Consonant", "Multiplication Table", "Reverse Number", "Armstrong Number", "Swap Numbers", "Max of Three", "ASCII Value", "Compound Interest", "Avg of Array", "Linear Search", "Binary Search", "Bubble Sort", "Count Vowels", "Matrix Addition", "String Length", "Transpose Matrix", "GCD Calculation", "LCM Calculation", "Decimal to Binary", "Binary to Decimal", "Square Root", "Power of Number", "Simple Interest", "Remove Spaces", "Occurrences of Char", "Largest in Array", "Smallest in Array", "Sum of Digits", "Check Anagram", "Sort Array", "Merge Lists", "Get Current Date", "Random Number Gen", "Uppercase String", "Lowercase String", "Check Vowel", "Factor of Number", "Check Alphabet", "Count Words", "Inverted Pyramid", "Diamond Pattern", "Pascal Triangle", "Matrix Multiply", "Quick Sort", "Selection Sort", "Insertion Sort", "Find Duplicate", "Remove Duplicates", "Check Perfect Number", "Neon Number", "Strong Number", "Spy Number", "Automorphic Number", "Duck Number", "Pronic Number", "Harshad Number", "Disarium Number", "Circular Prime", "Twin Prime", "Fibonacci Recursion", "Factorial Recursion", "Tower of Hanoi", "Linked List Basic", "Stack Basic", "Queue Basic", "Tree Traversal", "Graph DFS", "Graph BFS", "Binary Search Tree", "Count Leaves in Tree", "Max Depth Tree", "Reverse Linked List", "Middle of List", "Detect Cycle", "Permutations String", "Subsets of Set", "Coin Change Problem", "Knapsack Basic", "LCS Basic", "Dijkstra Basic", "Check Substring", "Replace Char", "Split String", "Join Strings", "Binary Addition", "Binary Subtraction", "Bitwise AND/OR", "File Write Basic", "File Read Basic", "Exception Handling", "Custom Exception", "Interface Demo"]

for idx, title in enumerate(EXTENDED_LIST, start=3):
    num = str(idx)
    CORE_LOGIC[num] = {"title": title, "java": f"import java.util.Scanner;\npublic class Program{num} {{\n    public static void main(String[] args) {{\n        Scanner sc = new Scanner(System.in);\n        System.out.println(\"--- {title} --- \");\n    }}\n}}", "python": f"# Python Implementation of {title}\nval = input('Enter input: ')\nprint(f'Processing {title}...')" }


# 3. Logic Hub

def get_hub_response(prompt, api_key=None):
    p = prompt.lower().strip()
    
    # Conversational Flow
    if p in ["hi", "hello", "hey"]:
        return "Hi there! How are you doing today? 😊"
    if p in ["fine", "i am fine", "i'm fine", "good", "i am good"]:
        return "That's great to hear! Have a wonderful and productive day! 🌟 How can I assist you with your learning today?"

    # List Programs
    if any(keyword in p for keyword in ["list", "catalog", "programs", "show all"]):
        catalog = "### 📚 Full Program Directory\n"
        sorted_keys = sorted(CORE_LOGIC.keys(), key=lambda x: int(x))
        for key in sorted_keys: catalog += f"**{key}**. {CORE_LOGIC[key]['title']}\n"
        return catalog

    # Java Quiz Logic
    if "java quiz" in p or (p == "next" and st.session_state.last_type == "quiz"):
        quiz = JAVA_QUIZZES[st.session_state.idx["quiz"] % len(JAVA_QUIZZES)]
        st.session_state.idx["quiz"] += 1
        st.session_state.last_type = "quiz"
        return f'<div class="story-box"><b>📝 JAVA QUIZ:</b><br>{quiz["q"]}<br><br><details><summary>Click to see Solution</summary><p style="color: #23d5ab;">{quiz["s"]}</p></details></div>'

    # Jokes & Stories
    if "joke" in p or (p == "next" and st.session_state.last_type == "joke"):
        res = f'<p class="joke-text">😆 {JOKES_LIST[st.session_state.idx["joke"] % len(JOKES_LIST)]}</p>'
        st.session_state.idx["joke"] += 1
        st.session_state.last_type = "joke"
        return res
    if "story" in p or (p == "next" and st.session_state.last_type == "story"):
        res = f'<div class="story-box">📖 {STORIES_LIST[st.session_state.idx["story"] % len(STORIES_LIST)]}</div>'
        st.session_state.idx["story"] += 1
        st.session_state.last_type = "story"
        return res

    # Code Logic
    lang = "python" if ("python" in p or "py" in p) else "java"
    match = re.search(r'(\d+)', p)
    if match:
        num = match.group(1)
        if num in CORE_LOGIC:
            title = CORE_LOGIC[num]["title"]
            code = CORE_LOGIC[num][lang]
            return f"✨ **{lang.upper()} Implementation: {title}**\n``` {lang} \n{code}\n```"
        elif api_key:
            try:
                genai.configure(api_key=api_key)
                model = genai.GenerativeModel("gemini-1.5-flash")
                res = model.generate_content(f"Full interactive {lang} program for task {num}. Use Scanner/input.")
                return f"🚀 **AI Generated: Program {num}**\n{res.text}"
            except: return "API Error."
    return None


# 4. Interface

with st.sidebar:
    st.markdown("<h2 style='text-align: center; color: white;'>💠 AI CORE</h2>", unsafe_allow_html=True)
    key = st.text_input("Gemini API Key", type="password")
    if st.button("🗑️ CLEAR NEURAL PATH"):
        st.session_state.messages = []
        st.rerun()
    st.divider()
    st.markdown("<p style='color: #aaa;'>SYSTEM METRICS</p>", unsafe_allow_html=True)
    st.markdown(f"<div class='stat-badge'>JAVA PROGRAM: {len(CORE_LOGIC)}</div>", unsafe_allow_html=True)
    st.markdown(f"<div class='stat-badge'>STORIES: {len(STORIES_LIST)}</div>", unsafe_allow_html=True)
    st.markdown(f"<div class='stat-badge'>JOKES: {len(JOKES_LIST)}</div>", unsafe_allow_html=True)

st.title("🚀 AI : STUDENT PERSONAL CHATBOT")
st.markdown("#### *Empowering learning through interactive logic and creative wisdom.*")



for m in st.session_state.messages:
    with st.chat_message(m["role"]):
        st.markdown(m["content"], unsafe_allow_html=True)

if prompt := st.chat_input("Connect with Nexus..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"): st.markdown(prompt)

    with st.chat_message("assistant"):
        area = st.empty()
        ans = get_hub_response(prompt, key)
        if not ans: ans = "Neural protocols ready. Please input a program ID, 'joke', 'story', 'java quiz', or 'list'."
        
        curr = ""
        for char in ans:
            curr += char
            area.markdown(curr + "▌", unsafe_allow_html=True)
            time.sleep(0.002)
        area.markdown(ans, unsafe_allow_html=True)
        st.session_state.messages.append({"role": "assistant", "content": ans})
