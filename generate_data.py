# Creates data/topic_facts.csv.
# Edge cases to test:
#   very short fact      : "RAM is volatile."  (Operating Systems / Memory)
#   contradicting facts  : the two TCP facts under Networks / Edge Test.
#                          The "connectionless" one is deliberately FALSE.
import csv, os

DATA = """
#DBMS|Keys
E|A primary key uniquely identifies each row in a table.
E|A primary key cannot contain NULL values.
M|A foreign key references a primary key or unique key, usually in another table.
M|A candidate key is a minimal set of attributes that uniquely identifies a row.
M|A composite key consists of two or more columns.
H|A superkey is any set of attributes that uniquely identifies a row.
#DBMS|Normalization
E|Normalization reduces data redundancy in a database.
M|First normal form requires every attribute value to be atomic.
M|Second normal form removes partial dependencies of non-prime attributes on a candidate key.
H|Third normal form removes transitive dependencies of non-prime attributes on candidate keys.
H|In Boyce-Codd normal form, the determinant of every non-trivial functional dependency is a superkey.
H|Fourth normal form deals with multivalued dependencies.
#DBMS|Transactions
E|The COMMIT command permanently saves the changes made by a transaction.
E|The ROLLBACK command undoes uncommitted changes of a transaction.
M|Atomicity means a transaction is completed entirely or not at all.
M|Durability means committed changes survive system failures.
M|Isolation controls how concurrent transactions see each other's changes.
H|Two-phase locking has a growing phase and a shrinking phase.
H|A dirty read occurs when a transaction reads uncommitted data written by another transaction.
#DBMS|SQL
E|The SELECT statement retrieves data from a database.
E|The WHERE clause filters rows before grouping.
M|The HAVING clause filters groups created by GROUP BY.
E|The TRUNCATE command removes all rows from a table but keeps its structure.
M|An INNER JOIN returns only the rows that satisfy the join condition.
M|A LEFT OUTER JOIN returns all rows from the left table and matching rows from the right table.
M|The UNION operator removes duplicate rows from the combined result.
H|A correlated subquery refers to columns of the outer query.
H|A clustered index determines the order in which table rows are stored.
#Operating Systems|Processes
E|A process is a program in execution.
E|The process control block stores information about a process.
M|Threads of the same process share its address space.
M|A context switch saves the state of one process and loads the state of another.
M|A zombie process has finished execution but still has an entry in the process table.
M|In Unix, the fork system call creates a new child process.
#Operating Systems|Scheduling
E|First Come First Served scheduling runs processes in order of arrival.
M|Round Robin scheduling gives each process a fixed time quantum.
M|Shortest Job First gives the minimum average waiting time for processes available at the same time.
M|Starvation occurs when a process waits indefinitely for a resource.
H|Aging prevents starvation by gradually raising the priority of waiting processes.
H|The convoy effect occurs in FCFS when short processes wait behind a long process.
#Operating Systems|Deadlock
E|A deadlock is a state where processes wait forever for resources held by each other.
M|Deadlock requires mutual exclusion, hold and wait, no preemption and circular wait.
M|The Banker's algorithm is used for deadlock avoidance.
H|With single-instance resources, a cycle in the resource allocation graph means deadlock.
M|A semaphore is an integer variable accessed through atomic wait and signal operations.
M|A critical section is code that accesses shared resources.
#Operating Systems|Memory
E|RAM is volatile.
E|Virtual memory lets a process use more memory than is physically available.
M|Paging divides logical memory into fixed-size pages.
M|Segmentation divides memory into variable-sized logical units.
M|A page fault occurs when a referenced page is not in main memory.
H|Thrashing occurs when a system spends more time paging than executing.
H|A translation lookaside buffer caches recent page table entries.
H|Belady's anomaly means more page frames can cause more page faults under FIFO.
H|Paging avoids external fragmentation but can cause internal fragmentation.
#Networks|Models
E|The OSI model has seven layers.
E|The physical layer transmits raw bits over a medium.
M|The data link layer organises bits into frames.
M|The network layer is responsible for logical addressing and routing.
M|The transport layer provides process-to-process delivery.
#Networks|Protocols
E|HTTP is used to transfer web pages.
E|DNS translates domain names into IP addresses.
E|SMTP is used to send email.
M|DHCP automatically assigns IP addresses to devices.
M|ARP maps an IPv4 address to a MAC address.
M|UDP does not guarantee delivery or ordering of datagrams.
M|TCP establishes a connection using a three-way handshake.
M|HTTPS uses TLS to encrypt HTTP communication.
H|TCP flow control uses a sliding window.
E|FTP is used to transfer files between computers.
M|ICMP is used to report network errors.
M|SSH provides encrypted remote login.
#Networks|Addressing and Devices
E|An IPv4 address is 32 bits long.
E|An IPv6 address is 128 bits long.
E|A MAC address is 48 bits long.
M|A router forwards packets between different networks.
M|A switch forwards frames using MAC addresses.
M|A hub repeats incoming signals to all other ports.
H|A /24 IPv4 subnet contains 256 addresses.
H|The IPv4 loopback address block is 127.0.0.0/8.
#Networks|Edge Test
E|TCP is a connection-oriented protocol.
E|TCP is a connectionless protocol.
"""

LEVEL = {"E": "Easy", "M": "Medium", "H": "Hard"}
rows = []
for line in DATA.strip().splitlines():
    if line.startswith("#"):
        subject, topic = line[1:].split("|")
    else:
        d, fact = line.split("|", 1)
        rows.append([f"F{len(rows) + 1:03d}", subject, topic, fact, LEVEL[d]])

os.makedirs("data", exist_ok=True)
with open("data/topic_facts.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["fact_id", "subject", "topic", "fact", "difficulty"])
    w.writerows(rows)
print(len(rows), "rows written")
