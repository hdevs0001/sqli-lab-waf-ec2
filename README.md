# SQL Injection EC2 Training Lab

A deliberately vulnerable Flask + SQLite demonstration, paired with a parameterised secure login. Use only on infrastructure you own or are authorised to test.

## 1. Install on Ubuntu EC2

```bash
sudo apt update
sudo apt install -y python3 python3-venv
mkdir -p ~/sqli-ec2-lab
cd ~/sqli-ec2-lab
# Copy/extract this project into this directory
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

The app listens on TCP 5000. In the EC2 security group, allow TCP 5000 **only from your current public IP /32** for this short lab. Do not use `0.0.0.0/0`. Visit `http://EC2-PUBLIC-IP:5000`.

## 2. Test the vulnerable route

Open **Vulnerable login**. First try the seed credentials:

- Username: `admin`
- Password: `LabPass123!`

Then log out and try this controlled test input:

- Username: `' OR '1'='1' -- `
- Password: `anything`

On the vulnerable route, the input is concatenated into SQL and can change the WHERE condition. The page displays the constructed query so you can understand why. This payload is for this local training app only.

## 3. Compare the secure route

Open **Secure login** and submit the same test input. It should fail because the route uses SQLite bound parameters (`?`) and passes values separately.

## 4. Add AWS WAF after the application test

Important: AWS WAF does not attach directly to a standalone EC2 instance. A common setup is:

`Internet → Application Load Balancer (ALB) + AWS WAF web ACL → EC2 target`

1. Put the EC2 instance behind an ALB and register it in a target group.
2. Restrict the EC2 security group so the application port accepts traffic only from the ALB security group.
3. Create an AWS WAF web ACL in the same region as the ALB.
4. Associate the web ACL with the ALB.
5. Add the AWS managed rule group **AWSManagedRulesSQLiRuleSet**. Start in **Count** mode to inspect matches, then move to **Block** after checking logs and false positives.
6. Enable WAF logging and review sampled requests / logs.

A WAF is an additional layer, not a replacement for parameterised SQL. The secure query is the primary fix. Also note that a WAF may not catch every SQL injection and can be bypassed if attackers can reach the EC2 origin directly.

## 5. Stop the lab

Press `Ctrl+C` in the terminal. Remove the temporary inbound security-group rule for port 5000. Delete `lab.db` if you want to reset the demo database; it will be recreated on next start.

## Lab limitations

- This is a teaching demo, not production authentication.
- Passwords are plain text only to keep the SQL injection concept visible. Never store passwords this way in real applications; use a modern password hash such as Argon2id or bcrypt.
- Use a production WSGI server and HTTPS for any real deployment.
