 docker-compose up -d
[+] Running 12/12
 ✔ db 11 layers [⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿⣿]      0B/0B      Pulled                                                                               27.4s 
   ✔ 589002ba0eae Already exists                                                                                                    0.0s 
   ✔ bf295aa7a64c Pull complete                                                                                                     0.7s 
   ✔ 6b36925b3510 Pull complete                                                                                                     0.9s 
   ✔ 385079160787 Pull complete                                                                                                     0.7s 
   ✔ dc66e2c13be5 Pull complete                                                                                                     1.4s 
   ✔ bfb0a9f61bdf Pull complete                                                                                                    22.0s 
   ✔ e0210f91556c Pull complete                                                                                                     1.6s 
   ✔ d513847b8a76 Pull complete                                                                                                     2.2s 
   ✔ fffbff44edaf Pull complete                                                                                                     2.4s 
   ✔ d7ea68590de1 Pull complete                                                                                                     5.0s 
   ✔ 4a8dcc9ff6fd Pull complete                                                                                                     3.1s 
[+] Running 0/3
 - Network lox_default         Created                                                                                              0.8s 
 - Volume "lox_postgres_data"  Created                                                                                              0.7s 
 - Container lox_db            Starting                                                                                             0.7s 
Error response from daemon: driver failed programming external connectivity on endpoint lox_db (5b8774fac174de5be5ab7c34635a430dddf1e4bc1ea88806f66ffd6e21ba07dc): Bind for 0.0.0.0:5432 failed: port is already allocated
(.venv) PS C:\Users\admin\Desktop\lox> 