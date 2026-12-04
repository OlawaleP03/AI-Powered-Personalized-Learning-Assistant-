"""Study content and research instruments used by the prototype.

Edit this file when you want to change questions, learning topics, questionnaire
items, or qualitative coding themes. No user-interface code lives here.
"""

import re

TOPICS = {
    "Binary numbers": {
        "summary": "Binary is a base-two number system that represents values using only 0 and 1. Each position represents a power of two, allowing computers to store and process numbers, text, images, and instructions electronically.",
        "learning_url": "https://www.csfieldguide.org.nz/en/chapters/data-representation/numbers/",
        "learning_url_label": "Computer Science Field Guide — Binary Numbers",
        "quiz_pairs": [
            ("Binary uses only the digits 0 and 1.", "Binary uses the digits 0 through 9."),
            ("Binary place values are powers of two.", "Binary place values are powers of ten."),
            ("Decimal 13 is 1101 in binary.", "Decimal 13 is 1110 in binary."),
            ("One bit can represent two possible values.", "One bit can represent ten possible values."),
            ("The binary place values 8, 4, and 1 add to 13.", "The binary place values 8, 2, and 1 add to 13."),
            ("The word bit is short for binary digit.", "The word bit is short for decimal table."),
            ("Binary 1010 represents decimal 10.", "Binary 1010 represents decimal 12."),
            ("Eight bits can represent 256 distinct unsigned patterns.", "Eight bits can represent only eight distinct patterns."),
            ("A position farther left in a binary number has a larger place value.", "Every position in a binary number has the same place value."),
            ("Leading zeros do not change the value of a positive binary number.", "Adding a leading zero doubles a positive binary number."),
        ],
        "challenge": "Convert decimal 13 to binary and explain your reasoning.",
        "accepted_terms": ["1101"],
        "reasoning_terms": ["8", "4", "1", "powers", "place"],
        "hints": [
            "Write the binary place values 8, 4, 2, and 1.",
            "Choose the place values that add up to 13.",
            "13 = 8 + 4 + 1, so the 2 position is the only zero.",
        ],
        "explanation": "Binary uses powers of two. Because 13 = 8 + 4 + 1, decimal 13 is 1101 in binary.",
        "reference": "Course reference: binary place values are powers of two: 1, 2, 4, 8, 16, and so on.",
        "comparison_text": "Binary represents values using powers of two. To convert 13, select 8, 4, and 1. These positions give 1101.",
    },
    "Variables": {
        "summary": "A variable is a named storage location whose value can be read and updated while a program runs. Assignment evaluates the expression on the right and stores the result in the variable on the left.",
        "learning_url": "https://docs.python.org/3/tutorial/introduction.html",
        "learning_url_label": "Python Tutorial — Variables and Assignment",
        "quiz_pairs": [
            ("A variable stores a value under a name.", "A variable permanently fixes a value that can never change."),
            ("Assignment evaluates the right-hand expression before storing it.", "Assignment stores the left side before evaluating the right side."),
            ("After x = 3 and x = x + 2, x is 5.", "After x = 3 and x = x + 2, x is 2."),
            ("A condition can control whether a block of code runs.", "A condition can only be used to name a file."),
            ("A loop repeats instructions while its rule allows repetition.", "A loop always runs exactly once."),
            ("Initializing a variable gives it an initial value.", "Initializing a variable permanently deletes it."),
            ("A variable name is also called an identifier.", "A variable name is also called a network packet."),
            ("Variable scope describes where a variable can be accessed.", "Variable scope describes the computer screen size."),
            ("A data type describes the kind of value stored in a variable.", "A data type is only the colour of a variable name."),
            ("Updating a variable replaces or changes its stored value.", "Updating a variable prevents its value from ever changing."),
        ],
        "challenge": "A program runs x = 3 followed by x = x + 2. Explain the final value of x.",
        "accepted_terms": ["5"],
        "reasoning_terms": ["add", "update", "assign", "store", "current"],
        "hints": [
            "Start with the current value stored in x.",
            "Evaluate the right side before updating the variable.",
            "The right side is 3 + 2; store the result back in x.",
        ],
        "explanation": "The program reads the current value 3, adds 2, and stores 5 back in x.",
        "reference": "Course reference: assignment evaluates the right-hand expression, then stores the result on the left.",
        "comparison_text": "An assignment evaluates the right-hand side first. Therefore x = x + 2 reads 3, adds 2, and stores 5.",
    },
    "Algorithms": {
        "summary": "An algorithm is a defined sequence of steps for solving a problem. Algorithm analysis compares how time or memory requirements grow as the input becomes larger, often using Big-O notation.",
        "learning_url": "https://opendsa-server.cs.vt.edu/",
        "learning_url_label": "OpenDSA — Algorithms and Analysis",
        "quiz_pairs": [
            ("An algorithm is a sequence of steps for solving a problem.", "An algorithm is only a programming language."),
            ("Linear search can inspect every item in the worst case.", "Linear search always checks only one item."),
            ("Binary search requires sorted data.", "Binary search requires the data to remain unsorted."),
            ("Binary search repeatedly removes half the remaining search space.", "Binary search always removes only one item from the search space."),
            ("Binary search typically runs in O(log n) time.", "Binary search typically runs in O(n²) time."),
            ("Big-O notation describes how resource use grows with input size.", "Big-O notation gives the exact running time on every computer."),
            ("An O(1) operation has constant-time growth.", "An O(1) operation must examine every input item."),
            ("A nested pair of full-length loops can produce O(n²) work.", "Two full nested loops always produce O(1) work."),
            ("A correct algorithm must produce the required output for valid inputs.", "Algorithm correctness depends only on using the shortest code."),
            ("Sorting data can make some later searches more efficient.", "Sorting data makes every later operation slower."),
        ],
        "challenge": "Why is binary search faster than linear search on a large sorted list?",
        "accepted_terms": ["log", "half"],
        "reasoning_terms": ["sorted", "middle", "divide", "discard", "o(log n)"],
        "hints": [
            "Think about how much of the list remains after each comparison.",
            "Binary search checks the middle and removes half the possibilities.",
            "Repeated halving produces logarithmic growth: O(log n).",
        ],
        "explanation": "Binary search repeatedly removes half the search space, so it is O(log n); linear search can inspect every item, so it is O(n).",
        "reference": "Course reference: binary search requires sorted data and typically runs in O(log n).",
        "comparison_text": "Linear search checks items in order. Binary search uses sorted data and discards half the list after each comparison, producing O(log n) complexity.",
    },
    "Data structures": {
        "summary": "Data structures organize information so programs can access and update it effectively. Stacks use last-in, first-out order, while queues use first-in, first-out order.",
        "learning_url": "https://openstax.org/books/introduction-computer-science/pages/3-1-introduction-to-data-structures-and-algorithms",
        "learning_url_label": "OpenStax — Data Structures and Algorithms",
        "quiz_pairs": [
            ("A stack follows last-in, first-out order.", "A stack follows first-in, first-out order."),
            ("A queue follows first-in, first-out order.", "A queue always removes the newest item first."),
            ("An undo history is commonly modeled with a stack.", "An undo history is commonly modeled with a printer queue."),
            ("Print jobs waiting in order can be modeled with a queue.", "Print jobs must always be modeled with a stack."),
            ("Choosing a data structure depends on the required access order.", "Every problem should use the same data structure."),
            ("An array stores elements in an indexed sequence.", "An array cannot store more than one element."),
            ("A linked list connects elements using links between nodes.", "A linked list requires every node to have the same memory address."),
            ("A tree represents hierarchical parent-child relationships.", "A tree can represent only a flat unordered list."),
            ("A hash table uses keys to locate associated values.", "A hash table can never associate keys with values."),
            ("A graph contains vertices and the edges connecting them.", "A graph contains no relationships between elements."),
        ],
        "challenge": "Explain when a queue is more appropriate than a stack and give one practical example.",
        "accepted_terms": ["queue", "first"],
        "reasoning_terms": ["fifo", "first-in", "oldest", "printer", "waiting"],
        "hints": [
            "Compare first-in, first-out with last-in, first-out.",
            "Think about situations where the oldest waiting item should be served first.",
            "A printer queue processes jobs in the order they arrive: FIFO.",
        ],
        "explanation": "A queue is appropriate when the earliest arriving item should be handled first. This is first-in, first-out behaviour, such as print jobs.",
        "reference": "Course reference: queues are FIFO; stacks are LIFO.",
        "comparison_text": "Queues follow first-in, first-out and suit waiting lines such as print jobs. Stacks follow last-in, first-out and suit undo history.",
    },
    "Computer networks": {
        "summary": "Computer networks connect devices so they can exchange data and share services. IP addresses identify network destinations, while DNS translates human-readable domain names into IP addresses.",
        "learning_url": "https://www.cisco.com/site/us/en/learn/training-certifications/training/netacad/index.html",
        "learning_url_label": "Cisco Networking Academy — Networking Basics",
        "quiz_pairs": [
            ("An IP address identifies a network destination.", "An IP address is only a person's username."),
            ("DNS translates domain names into IP addresses.", "DNS converts passwords into usernames."),
            ("A domain name is designed to be easier for people to remember than an IP address.", "A domain name can never be read by people."),
            ("Routers help forward packets between networks.", "Routers are used only to edit text documents."),
            ("Network protocols define rules for communication.", "Network protocols remove all communication rules."),
            ("A packet is a formatted unit of data sent across a network.", "A packet is only a physical network cable."),
            ("A network switch commonly connects devices within a local network.", "A network switch is used only to store website passwords."),
            ("TCP provides reliable ordered delivery between applications.", "TCP intentionally delivers data in a random order without checking it."),
            ("A router uses destination information to forward traffic.", "A router forwards traffic without examining destination information."),
            ("Bandwidth describes the potential data-carrying capacity of a connection.", "Bandwidth is the physical length of a password."),
        ],
        "challenge": "Explain the difference between an IP address and a domain name.",
        "accepted_terms": ["address", "name"],
        "reasoning_terms": ["dns", "network", "device", "translate", "human"],
        "hints": [
            "One identifies a network destination; the other is easier for people to remember.",
            "Think about what DNS translates.",
            "DNS maps a human-readable domain name to an IP address.",
        ],
        "explanation": "An IP address identifies a network destination. A domain name is a human-readable label that DNS translates to an IP address.",
        "reference": "Course reference: DNS resolves domain names to IP addresses used for network routing.",
        "comparison_text": "Computers route traffic using IP addresses. People commonly use domain names, while DNS performs the translation between them.",
    },
    "Databases": {
        "summary": "A relational database stores structured data in tables made of rows and columns. Primary keys uniquely identify records, and foreign keys connect related records across tables.",
        "learning_url": "https://www.postgresql.org/docs/current/tutorial.html",
        "learning_url_label": "PostgreSQL Tutorial — Relational Databases",
        "quiz_pairs": [
            ("A relational database organizes data into tables.", "A relational database cannot contain tables."),
            ("A primary key uniquely identifies a row.", "A primary key should identify many rows ambiguously."),
            ("A foreign key can connect related tables.", "A foreign key prevents tables from having relationships."),
            ("A table row represents one record.", "A table row always represents an entire database."),
            ("SQL can be used to query relational data.", "SQL is used only to draw images."),
            ("A table column represents an attribute or field.", "A table column always represents a complete database server."),
            ("A database query requests or modifies data according to instructions.", "A database query can only rename the computer."),
            ("A transaction groups related database operations as one logical unit.", "A transaction prevents databases from performing operations."),
            ("An index can improve the speed of selected database lookups.", "An index always forces every lookup to scan every row."),
            ("Normalization helps reduce unnecessary duplication in relational data.", "Normalization is designed to maximize unnecessary duplication."),
        ],
        "challenge": "Why is a primary key important in a relational database table?",
        "accepted_terms": ["unique"],
        "reasoning_terms": ["identify", "record", "row", "duplicate", "relationship"],
        "hints": [
            "Think about how a database distinguishes one row from every other row.",
            "A primary key must uniquely identify a record.",
            "Keys also allow related tables to refer to the correct record.",
        ],
        "explanation": "A primary key uniquely identifies each row, prevents ambiguous records, and supports reliable relationships between tables.",
        "reference": "Course reference: a primary key is unique and cannot be null for a valid table record.",
        "comparison_text": "Relational tables use a primary key to identify each record uniquely. Foreign keys can then reference those records from other tables.",
    },
    "Cybersecurity fundamentals": {
        "summary": "Cybersecurity protects systems, networks, and data from unauthorized access, disruption, or damage. Strong authentication, software updates, cautious data handling, and verification reduce common risks.",
        "learning_url": "https://www.cisa.gov/secure-our-world",
        "learning_url_label": "CISA Secure Our World — Cybersecurity Basics",
        "quiz_pairs": [
            ("Multi-factor authentication requires more than one type of evidence.", "Multi-factor authentication means reusing one password twice."),
            ("A stolen password alone may be insufficient when another factor is required.", "A second factor makes a stolen password more useful to an attacker."),
            ("Software updates can repair known security weaknesses.", "Software updates always create security weaknesses."),
            ("Phishing attempts often try to obtain credentials or sensitive information.", "Phishing is a method for safely storing passwords."),
            ("Sensitive information should be shared only through approved secure processes.", "Sensitive information should be posted publicly for convenience."),
            ("Encryption transforms readable data into a protected form using a key.", "Encryption intentionally publishes readable data to everyone."),
            ("Least privilege gives users only the access needed for their tasks.", "Least privilege gives every user unrestricted administrator access."),
            ("A backup can help restore data after loss or ransomware.", "A backup guarantees that data can never be lost under any circumstance."),
            ("A firewall can filter network traffic according to security rules.", "A firewall is used only to increase monitor brightness."),
            ("Verifying a link before opening it can reduce phishing risk.", "Opening every unexpected link immediately reduces phishing risk."),
        ],
        "challenge": "Explain why multi-factor authentication is safer than using only a password.",
        "accepted_terms": ["factor"],
        "reasoning_terms": ["password", "device", "identity", "stolen", "verify"],
        "hints": [
            "Consider what happens if an attacker steals the password.",
            "The second factor should come from a different category of evidence.",
            "A stolen password alone is insufficient when another device or biometric factor is required.",
        ],
        "explanation": "Multi-factor authentication requires independent evidence. A stolen password alone cannot provide access when another factor is still required.",
        "reference": "Course reference: authentication factors include something you know, have, or are.",
        "comparison_text": "Passwords can be stolen or guessed. Multi-factor authentication combines independent evidence, reducing the risk from one compromised credential.",
    },
}


def build_sample_assessments(topic_name: str, question_count: int = 5) -> tuple[list[dict], list[dict]]:
    """Create mixed-format parallel pre/post tests for one built-in topic."""
    topic = TOPICS[topic_name]
    pairs = topic["quiz_pairs"]
    candidate_terms = [*topic["accepted_terms"], *topic["reasoning_terms"]]

    def gap_answer(statement: str) -> str:
        for candidate in sorted(candidate_terms, key=len, reverse=True):
            if re.search(rf"\b{re.escape(candidate)}\b", statement, flags=re.IGNORECASE):
                return candidate
        words = re.findall(r"[A-Za-z0-9()²]+", statement)
        return max(words, key=len)

    gap_answers = [gap_answer(true_statement) for true_statement, _ in pairs]
    pre_pattern = ["true_false", "multiple_choice", "fill_gap", "multiple_choice", "fill_gap"]
    post_pattern = ["multiple_choice", "fill_gap", "true_false", "fill_gap", "multiple_choice"]

    def build_item(serial_index: int, question_format: str, post_form: bool) -> dict:
        fact_index = serial_index % len(pairs)
        true_statement, false_statement = pairs[fact_index]
        answer_term = gap_answers[fact_index]
        hint = (
            f"This item focuses on '{answer_term}' within {topic_name.lower()}. Recall its definition, "
            "role, or result before comparing the choices; do not rely on one familiar word alone."
        )
        study_guidance = (
            f"Key idea: {true_statement} "
            f"Study it by explaining why this statement is accurate for {topic_name.lower()} and why "
            f"the alternative statement—'{false_statement}'—is inaccurate."
        )
        common = {
            "hint": hint,
            "study_guidance": study_guidance,
            "reference": topic["reference"],
            "explanation": f"{true_statement} {topic['explanation']}",
        }

        if question_format == "true_false":
            use_true = (serial_index + int(post_form)) % 2 == 0
            statement = true_statement if use_true else false_statement
            return {
                **common,
                "question_type": "True or false",
                "question": f"True or false: {statement}",
                "options": ["True", "False"],
                "answer": "True" if use_true else "False",
            }

        if question_format == "multiple_choice":
            distractors = [false_statement]
            for offset in range(1, len(pairs)):
                candidate = pairs[(fact_index + offset) % len(pairs)][1]
                if candidate not in distractors:
                    distractors.append(candidate)
                if len(distractors) == 3:
                    break
            options = [true_statement, *distractors]
            rotation = (serial_index + int(post_form)) % len(options)
            options = options[rotation:] + options[:rotation]
            return {
                **common,
                "question_type": "Multiple choice",
                "question": (
                    f"Which statement about {topic_name.lower()} is accurate? "
                    f"Select the best answer for item {fact_index + 1}."
                ),
                "options": options,
                "answer": true_statement,
            }

        cloze = re.sub(
            rf"\b{re.escape(answer_term)}\b",
            "_____",
            true_statement,
            count=1,
            flags=re.IGNORECASE,
        )
        options = [answer_term]
        for candidate in gap_answers:
            if candidate.lower() != answer_term.lower() and candidate not in options:
                options.append(candidate)
            if len(options) == 4:
                break
        while len(options) < 4:
            options.append(f"alternative {len(options)}")
        rotation = (serial_index + int(post_form)) % len(options)
        options = options[rotation:] + options[:rotation]
        return {
            **common,
            "hint": (
                f"Read the whole {topic_name.lower()} sentence and use the words around the blank. "
                "Choose the term that makes both the grammar and the technical meaning correct."
            ),
            "question_type": "Fill in the gap",
            "question": f"Fill in the gap: {cloze}",
            "options": options,
            "answer": answer_term,
        }

    pre_test = []
    post_test = []
    for index in range(question_count):
        cycle = index // len(pairs)
        pre_format = pre_pattern[(index + cycle) % len(pre_pattern)]
        post_format = post_pattern[(index + cycle) % len(post_pattern)]
        pre_test.append(build_item(index, pre_format, False))
        post_test.append(build_item(index, post_format, True))
    return pre_test, post_test


QUESTIONNAIRE = {
    "usefulness": "The learning method helped me understand the concepts.",
    "ease_of_use": "The learning method was easy to use.",
    "trust": "I knew when an explanation needed verification.",
    "engagement": "The activity kept me engaged.",
    "future_use": "I would use this learning method again.",
}


THEME_PATTERNS = {
    "Helpful explanations": ["help", "clear", "example", "understand", "hint", "feedback"],
    "Errors or confusion": ["wrong", "error", "incorrect", "confus", "unclear", "mislead"],
    "Verification": ["verify", "check", "reference", "source", "confirm", "compare"],
    "Privacy": ["privacy", "personal", "data", "name", "confidential"],
    "Dependence": ["depend", "rely", "copy", "without thinking", "answer for me"],
}
