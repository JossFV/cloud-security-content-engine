import os
import random
import json 
from database import save_post
from datetime import datetime
from content import generate_article, validate_post
from api_client import get_facebook_page_token
from history import load_history, save_history, select_unpublished_topic
from publisher import publish_content
from campaign import plan_campaign
from rotation import next_format, prefer_style

page_name = "Cloud Security Daily"
main_topic = "Cloud Security"

categories = [
    "Cloud Security",
    "IAM",
    "AWS Security",
    "Azure Security",
    "Kubernetes Security",
    "DevSecOps",
    "Cloud Threat Intelligence",
    "Cloud Security Posture Management"

]

state_file = "category_state.json"

topics = {
    "Stories": [
        "Leaked Access Key",
        "Public Bucket Exposure",
        "Phishing To Cloud Access",
        "Vulnerable Container Image",
    ],
    "Explainers": [
        "Zero Trust Explained",
        "Shared Responsibility Explained",
    ],
    "Promos": [
        "Follow For Cheat Sheets",
        "Follow For Beginners",
        "Follow For Career",
    ],
    "Cheat Sheets": [
        "AWS Security Skill Map",
        "Cloud Security Services Comparison",
        "Data Security Controls",
        "Cloud Security Engineer",
        "Azure Security Skill Map",
        "Cloud Security For Beginners",
    ],
    "IAM": [
        "Least Privilege",
        "Multi-Factor Authentication",
        "Roles",
        "Policies"
    ],
    "AWS Security" : [
        "S3 Security",
        "CloudTrail",
        "GuardDuty",
        "KMS"
    ],
    "Azure Security": [
        "Microsoft Entra ID",
        "Azure RBAC",
        "Key Vault",
        "Defender for Cloud"
    ],
    "Cloud Security": [
        "Cloud Misconfigurations",
        "Data Protection",
        "Encryption",
        "Security Monitoring"
    ],
    "DevSecOps": [
        "CI/CD Security",
        "Dependency Scanning",
        "Secrets Management",
        "Infrastructure as Code Security"
    ],
    "Cloud Threat Intelligence": [
        "Threat Detection",
        "Indicators of Compromise",
        "Threat Hunting",
        "Attack Patterns"
    ],
    "Kubernetes Security": [
        "RBAC",
        "Network Policies",
        "Secrets",
        "Pod Security"
    ], 
     "Cloud Security Posture Management": [
        "Security Findings",
        "Configuration Assessment",
        "Compliance",
        "Risk Management"
    ]
}

knowledge_base = {
    "Leaked Access Key": {
        "description": "How one secret in code becomes an incident.",
        "importance": "Clear examples make cloud security easier to apply."
    },
    "Public Bucket Exposure": {
        "description": "How a storage setting can expose private data.",
        "importance": "Clear examples make cloud security easier to apply."
    },
    "Phishing To Cloud Access": {
        "description": "How a phishing message can reach your account.",
        "importance": "Clear examples make cloud security easier to apply."
    },
    "Vulnerable Container Image": {
        "description": "How an old image carries flaws into production.",
        "importance": "Clear examples make cloud security easier to apply."
    },
    "Zero Trust Explained": {
        "description": "Never trust by default, always verify.",
        "importance": "Clear examples make cloud security easier to apply."
    },
    "Shared Responsibility Explained": {
        "description": "The shared responsibility model in simple words.",
        "importance": "Clear examples make cloud security easier to apply."
    },
    "Follow For Cheat Sheets": {
        "description": "Short visual lessons you can save and review.",
        "importance": "Clear examples make cloud security easier to apply."
    },
    "Follow For Beginners": {
        "description": "Start with the basics, one post at a time.",
        "importance": "Clear examples make cloud security easier to apply."
    },
    "Follow For Career": {
        "description": "Ideas to study and practice cloud security.",
        "importance": "Clear examples make cloud security easier to apply."
    },
    "AWS Security Skill Map": {
        "description": "Nine AWS security areas, from foundations to automation.",
        "importance": "A clear map makes cloud security easier to learn and apply."
    },
    "Cloud Security Services Comparison": {
        "description": "The main security services in AWS, Azure and Google Cloud.",
        "importance": "A clear map makes cloud security easier to learn and apply."
    },
    "Data Security Controls": {
        "description": "Six types of controls that protect data in the cloud.",
        "importance": "A clear map makes cloud security easier to learn and apply."
    },
    "Cloud Security Engineer": {
        "description": "What a cloud security engineer does and why it matters.",
        "importance": "A clear map makes cloud security easier to learn and apply."
    },
    "Azure Security Skill Map": {
        "description": "The core areas of Azure security at a glance.",
        "importance": "A clear map makes cloud security easier to learn and apply."
    },
    "Cloud Security For Beginners": {
        "description": "A practical study path to start in cloud security.",
        "importance": "A clear map makes cloud security easier to learn and apply."
    },
    "KMS": {
        "description": "AWS Key Management Service helps organizations create and manage encryption keys.",
        "importance": "Proper key management helps protect sensitive data from unauthorized access.",
        "security_tip": "Use least privilege when granting access to KMS keys and monitor key usage."
    },

    "CloudTrail": {
        "description": "AWS CloudTrail records activity and API calls in AWS environments.",
        "importance": "CloudTrail helps security teams investigate suspicious activity and understand changes made to cloud resources.",
        "security_tip": "Enable CloudTrail across your AWS accounts and protect logs from unauthorized modification."
    },

    "Least Privilege": {
        "description": "Least privilege means giving users and services only the permissions they need to perform their tasks.",
        "importance": "Limiting permissions reduces the impact of compromised accounts and unauthorized actions.",
        "security_tip": "Review IAM permissions regularly and remove permissions that are no longer required."
    },

    "Threat Detection": {
        "description": "Threat detection identifies suspicious activity that may indicate an attack against cloud resources.",
        "importance": "Early detection helps security teams respond to threats before they cause significant damage.",
        "security_tip": "Monitor cloud activity continuously and investigate unusual behavior."
    },

    "Indicators of Compromise": {
        "description": "Indicators of compromise are signs that may indicate malicious activity in a cloud environment.",
        "importance": "Recognizing indicators of compromise helps security teams investigate and contain security incidents.",
        "security_tip": "Maintain useful logs and investigate suspicious IP addresses, accounts, and activities."
    },

    "Threat Hunting": {
        "description": "Threat hunting proactively searches cloud environments for suspicious activity that automated detection may miss.",
        "importance": "Proactive hunting can uncover hidden threats before they become major security incidents.",
        "security_tip": "Use logs, behavioral patterns, and threat intelligence to investigate unusual cloud activity."
    },

    "Attack Patterns": {
        "description": "Attack patterns describe common techniques adversaries use to compromise cloud environments.",
        "importance": "Understanding attacker behavior helps security teams identify and defend against common attack techniques.",
        "security_tip": "Map observed activity to known attack techniques and strengthen controls against them."
    },

"Microsoft Entra ID": {
        "description": "Microsoft Entra ID is a cloud identity and access management service used to control access to resources and applications.",
        "importance": "Strong identity controls help prevent unauthorized access to cloud resources.",
        "security_tip": "Use strong authentication and review identity permissions regularly."
    },

    "Azure RBAC": {
        "description": "Azure Role-Based Access Control helps manage who can access Azure resources and what actions they can perform.",
        "importance": "Proper role assignments reduce excessive permissions and limit unauthorized actions.",
        "security_tip": "Assign the minimum role required and regularly review Azure RBAC assignments."
    },

    "Key Vault": {
        "description": "Azure Key Vault helps securely store and manage secrets, encryption keys, and certificates.",
        "importance": "Protecting secrets and cryptographic keys is essential for securing applications and cloud resources.",
        "security_tip": "Restrict access to Key Vault and regularly review which identities can access stored secrets and keys."
    },

    "Defender for Cloud": {
        "description": "Microsoft Defender for Cloud provides security posture management and threat protection capabilities for cloud environments.",
        "importance": "Security visibility helps organizations identify weaknesses and respond to threats across their cloud resources.",
        "security_tip": "Review security recommendations regularly and prioritize high-risk findings."
    },
   "Security Findings": {
        "description": "Security findings are identified issues or weaknesses discovered in cloud environments.",
        "importance": "Reviewing security findings helps organizations identify and prioritize risks before they are exploited.",
        "security_tip": "Prioritize high-risk findings and track remediation until the issue is resolved."
    },

    "Configuration Assessment": {
        "description": "Configuration assessment evaluates cloud resources against security best practices and organizational requirements.",
        "importance": "Secure configurations reduce the risk of accidental exposure and unauthorized access.",
        "security_tip": "Regularly assess cloud configurations and correct resources that do not meet security requirements."
    },

    "Compliance": {
        "description": "Cloud compliance involves ensuring cloud environments meet applicable security standards, regulations, and organizational policies.",
        "importance": "Maintaining compliance helps organizations reduce regulatory risk and demonstrate that security controls are being properly managed.",
        "security_tip": "Regularly review cloud resources and security controls against the requirements that apply to your organization."
    },

    "Risk Management": {
        "description": "Cloud risk management identifies, evaluates, and prioritizes security risks affecting cloud resources and services.",
        "importance": "Understanding and prioritizing cloud risks helps security teams focus resources on the most important security issues.",
        "security_tip": "Prioritize risks based on their potential impact and likelihood, then track remediation."
    },
    "RBAC": {
        "description": "Role-Based Access Control in Kubernetes controls which users and services can perform specific actions on cluster resources.",
        "importance": "Proper RBAC configuration reduces unauthorized access and limits the impact of compromised accounts.",
        "security_tip": "Follow least privilege when assigning Kubernetes roles and review permissions regularly."
    },

    "Network Policies": {
        "description": "Kubernetes Network Policies control how traffic is allowed between pods and other network endpoints.",
        "importance": "Network segmentation can limit lateral movement if a workload is compromised.",
        "security_tip": "Use restrictive network policies and allow only the communication that workloads actually require."
    },

    "Secrets": {
        "description": "Kubernetes Secrets provide a mechanism for storing sensitive information such as credentials, tokens, and keys.",
        "importance": "Poorly protected secrets can expose credentials and allow unauthorized access to applications or infrastructure.",
        "security_tip": "Restrict access to Kubernetes Secrets and avoid exposing sensitive values in application code or container images."
    },

    "Pod Security": {
        "description": "Pod security controls help restrict risky behaviors and configurations that workloads can use inside a Kubernetes cluster.",
        "importance": "Strong pod security reduces the ability of compromised workloads to affect the cluster or other resources.",
        "security_tip": "Use restrictive pod security settings and prevent unnecessary privileges in workloads."
    },
     "Cloud Misconfigurations": {
        "description": "Cloud misconfigurations occur when cloud resources are deployed with insecure settings or permissions.",
        "importance": "Misconfigured cloud resources can expose sensitive data and services to unauthorized users.",
        "security_tip": "Regularly review cloud configurations and follow security best practices when deploying resources."
    },

    "Data Protection": {
        "description": "Cloud data protection involves securing sensitive information throughout its storage, processing, and transmission.",
        "importance": "Strong data protection controls help prevent unauthorized access, disclosure, and loss of sensitive information.",
        "security_tip": "Classify sensitive data and apply appropriate access controls, encryption, and monitoring."
    },

    "Encryption": {
        "description": "Encryption protects data by transforming it into a form that cannot be easily understood without the appropriate key.",
        "importance": "Encryption helps protect sensitive information from unauthorized access when data is stored or transmitted.",
        "security_tip": "Use strong encryption standards and manage encryption keys securely."
    },

    "Security Monitoring": {
        "description": "Cloud security monitoring involves continuously observing cloud activity, configurations, and events for suspicious behavior.",
        "importance": "Effective monitoring helps security teams detect threats and investigate security incidents quickly.",
        "security_tip": "Centralize important security logs and establish alerts for suspicious or high-risk activity."
    },
     "CI/CD Security": {
        "description": "CI/CD security integrates security controls into the continuous integration and continuous delivery pipeline.",
        "importance": "Securing CI/CD pipelines helps prevent vulnerable or malicious code from reaching production environments.",
        "security_tip": "Protect CI/CD credentials and scan code and dependencies before deployment."
    },

    "Dependency Scanning": {
        "description": "Dependency scanning identifies known security vulnerabilities in third-party libraries and packages used by applications.",
        "importance": "Vulnerable dependencies can introduce security weaknesses into otherwise secure applications.",
        "security_tip": "Scan dependencies regularly and update vulnerable packages to supported secure versions."
    },

    "Secrets Management": {
        "description": "Secrets management protects sensitive values such as API keys, passwords, tokens, and credentials used by applications and pipelines.",
        "importance": "Exposed secrets can provide attackers with direct access to applications, cloud resources, or infrastructure.",
        "security_tip": "Never hard-code secrets in source code and use a dedicated secrets management solution."
    },

    "Infrastructure as Code Security": {
        "description": "Infrastructure as Code security analyzes infrastructure definitions for insecure configurations before cloud resources are deployed.",
        "importance": "Finding configuration weaknesses before deployment helps prevent insecure infrastructure from reaching production.",
        "security_tip": "Scan Infrastructure as Code files for security issues before merging and deploying changes."
    },
     "Multi-Factor Authentication": {
        "description": "Multi-Factor Authentication requires users to provide additional verification when accessing cloud resources.",
        "importance": "MFA reduces the risk of unauthorized access when passwords or other credentials are compromised.",
        "security_tip": "Enable MFA for privileged accounts and use strong authentication methods."
    },

    "Roles": {
        "description": "IAM roles provide temporary permissions that users, applications, and services can assume to access cloud resources.",
        "importance": "Using roles instead of long-lived credentials can reduce credential exposure and improve access control.",
        "security_tip": "Use roles with the minimum permissions required and avoid unnecessary long-lived access keys."
    },

    "Policies": {
        "description": "IAM policies define which actions identities can perform on specific cloud resources.",
        "importance": "Well-designed policies help enforce least privilege and prevent unauthorized actions.",
        "security_tip": "Review IAM policies regularly and remove permissions that are not required."
    },

    "S3 Security": {
        "description": "Amazon S3 security involves controlling access to buckets and objects and protecting stored data.",
        "importance": "Incorrect S3 permissions can expose sensitive data to unauthorized users.",
        "security_tip": "Block unnecessary public access and regularly review bucket permissions and policies."
    },

    "GuardDuty": {
        "description": "Amazon GuardDuty is a threat detection service that analyzes AWS activity and data sources for suspicious behavior.",
        "importance": "Threat detection can help security teams identify potentially malicious activity in AWS environments.",
        "security_tip": "Enable GuardDuty in relevant AWS accounts and investigate high-severity findings promptly."
    }
}
security_tips = [
    "use strong passwords and enable MFA.",
    "keep cloud systems updated and patched.",
    "follow the principle of least privilege.",
    "monitor cloud activity for suspicious behavior."
]

def load_used_categories():
    try:
        with open(state_file, "r") as file:
            used_categories = json.load(file)
    except FileNotFoundError:
        used_categories = []

    return used_categories

def select_category():
    used_categories = load_used_categories()

    available_categories = [
        category for category in categories
        if category not in used_categories
    ]

    if not available_categories:
        used_categories = []
        available_categories = categories.copy()

    selected_category = random.choice(available_categories)
    selected_topic = random.choice(topics[selected_category])
    selected_tip = random.choice(security_tips)

    used_categories.append(selected_category)

    with open(state_file, "w") as file:
        json.dump(used_categories, file, indent=4)

    return selected_category, selected_topic, selected_tip

def run():
    print("Generating Cloud Security content...")

    wanted = os.getenv("FORCE_TOPIC", "").strip().lower()
    candidates = {
        category: [name for name in names
                   if not wanted or name.lower() == wanted]
        for category, names in topics.items()
    }

    history = load_history()
    if not wanted:
        candidates = plan_campaign(
            prefer_style(plan_campaign(candidates, history), history),
            history)
    selection = select_unpublished_topic(candidates, history)

    if selection is None:
        raise SystemExit("No unpublished topics left.")

    category, topic = selection
    post_title = f"Cloud Security Tip: {category}"

    article = generate_article(
        topic,
        random.choice(security_tips),
        knowledge_base[topic]
    )

    if not validate_post(post_title, article):
        raise SystemExit("Post failed quality control.")

    if not get_facebook_page_token():
        raise SystemExit("Facebook token is missing.")

    post_format = os.getenv("POST_FORMAT", "")
    if post_format not in ("image", "video", "text"):
        post_format = next_format(history)

    created_at = datetime.now().isoformat()
    entry = {
        "category": category,
        "topic": topic,
        "format": post_format,
        "status": "pending",
        "created_at": created_at,
        "post_id": None
    }
    history.append(entry)
    save_history(history)

    result, status = publish_content(topic, post_format)

    if status == 200 and result and result.get("id"):
        entry["status"] = "published"
        entry["post_id"] = result["id"]
    elif status is not None and 400 <= status < 500:
        entry["status"] = "failed"

    save_history(history)
    save_post(category, topic, post_title, article, entry["status"], created_at)

    print(f"{category} / {topic}: {entry['status']} (HTTP {status})")

    if entry["status"] != "published":
        raise SystemExit("Publication was not confirmed.")

if __name__ == "__main__":
    run()