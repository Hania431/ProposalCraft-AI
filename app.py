import streamlit as st
import time
from groq import Groq
from fpdf import FPDF
import datetime

# Initialize session state
if 'client_info' not in st.session_state:
    st.session_state.client_info = ''
if 'company' not in st.session_state:
    st.session_state.company = ''
if 'industry' not in st.session_state:
    st.session_state.industry = ''
if 'location' not in st.session_state:
    st.session_state.location = ''
if 'problem' not in st.session_state:
    st.session_state.problem = ''
if 'budget' not in st.session_state:
    st.session_state.budget = ''
if 'website' not in st.session_state:
    st.session_state.website = ''

# Page Configuration
st.set_page_config(
    page_title="ProposalCraft AI",
    page_icon="📄",
    layout="wide"
)

# Custom CSS for styling
st.markdown("""
<style>
.client-card {
    background: #f8faff;
    border: 1px solid #e0e7ff;
    border-radius: 12px;
    padding: 20px;
    margin: 10px 0;
}
.step-box {
    background: #f0fdf4;
    border-left: 4px solid #22c55e;
    padding: 10px 16px;
    border-radius: 6px;
    margin: 4px 0;
    font-size: 15px;
}
.tag {
    display: inline-block;
    background: #ede9fe;
    color: #5b21b6;
    padding: 3px 12px;
    border-radius: 20px;
    font-size: 13px;
    margin: 2px;
    font-weight: 500;
}
.budget-tag {
    display: inline-block;
    background: #dcfce7;
    color: #15803d;
    padding: 3px 12px;
    border-radius: 20px;
    font-size: 13px;
    margin: 2px;
    font-weight: 500;
}
</style>
""", unsafe_allow_html=True)

# Sample Client Database
SAMPLE_CLIENTS = {
    "AI / Chatbot Development": [
        {"company": "ShopEase", "industry": "E-commerce", "location": "USA", "problem": "Losing customers at checkout, needs AI support chatbot", "budget": "$2,000 - $5,000", "website": "shopease.com"},
        {"company": "HealthFirst Clinic", "industry": "Healthcare", "location": "UK", "problem": "Overwhelmed front desk, needs AI appointment booking bot", "budget": "$1,500 - $3,000", "website": "healthfirst.co.uk"},
        {"company": "EduSpark", "industry": "EdTech", "location": "Canada", "problem": "Students need 24/7 Q&A help, wants AI tutor chatbot", "budget": "$3,000 - $6,000", "website": "eduspark.ca"},
        {"company": "LegalEase", "industry": "Legal", "location": "Australia", "problem": "Clients wait too long for basic legal queries, needs AI assistant", "budget": "$4,000 - $8,000", "website": "legalease.com.au"}
    ],
    "Web Development": [
        {"company": "GreenGrocer", "industry": "Food Delivery", "location": "Australia", "problem": "Outdated website losing mobile users, needs modern redesign", "budget": "$1,000 - $3,000", "website": "greengrocer.com.au"},
        {"company": "LuxeStay", "industry": "Real Estate", "location": "UAE", "problem": "No online booking system, needs property listing website", "budget": "$3,000 - $7,000", "website": "luxestay.ae"},
        {"company": "FitLife Studio", "industry": "Fitness", "location": "USA", "problem": "No online presence, needs website with class booking", "budget": "$1,500 - $4,000", "website": "fitlifestudio.com"},
        {"company": "ArtisanBakes", "industry": "Food & Bakery", "location": "UK", "problem": "Taking orders on WhatsApp manually, needs e-commerce website", "budget": "$800 - $2,000", "website": "artisanbakes.co.uk"}
    ],
    "Python Automation": [
        {"company": "DataPulse Agency", "industry": "Marketing", "location": "Germany", "problem": "Manual reporting takes 10hrs/week, needs automated dashboard", "budget": "$1,000 - $2,500", "website": "datapulse.de"},
        {"company": "SwiftLogistics", "industry": "Supply Chain", "location": "India", "problem": "Manual invoice processing, wants Python automation script", "budget": "$500 - $1,500", "website": "swiftlogistics.in"},
        {"company": "NovaRecruit", "industry": "HR", "location": "USA", "problem": "Screening 500 CVs manually, needs AI resume filtering tool", "budget": "$2,000 - $4,000", "website": "novarecruit.com"},
        {"company": "RetailMax", "industry": "Retail", "location": "Canada", "problem": "Inventory tracking in Excel, needs automated system", "budget": "$1,500 - $3,000", "website": "retailmax.ca"}
    ],
    "Content Writing": [
        {"company": "BloomCosmetics", "industry": "Beauty", "location": "UK", "problem": "Product descriptions are weak, needs AI-powered copy", "budget": "$500 - $1,500", "website": "bloomcosmetics.co.uk"},
        {"company": "TravelNest", "industry": "Travel", "location": "Singapore", "problem": "Blog traffic is low, needs SEO content strategy", "budget": "$800 - $2,000", "website": "travelnest.sg"},
        {"company": "CloudSaaS Inc.", "industry": "SaaS", "location": "USA", "problem": "Onboarding emails have low open rate, needs email rewrite", "budget": "$600 - $1,200", "website": "cloudsaas.com"},
        {"company": "FreshMeals", "industry": "Food", "location": "UAE", "problem": "Social media content is boring, needs engaging posts", "budget": "$400 - $1,000", "website": "freshmeals.ae"}
    ],
    "Graphic Design": [
        {"company": "NovaTech Startup", "industry": "Technology", "location": "USA", "problem": "No brand identity, needs logo and complete branding kit", "budget": "$500 - $1,500", "website": "novatech.io"},
        {"company": "PureWellness", "industry": "Health", "location": "Canada", "problem": "Outdated logo and packaging design needs refresh", "budget": "$800 - $2,000", "website": "purewellness.ca"},
        {"company": "UrbanEats", "industry": "Restaurant", "location": "UK", "problem": "Menu and social media graphics look unprofessional", "budget": "$400 - $1,000", "website": "urbaneats.co.uk"},
        {"company": "KidsSpark", "industry": "Education", "location": "Australia", "problem": "Needs colorful educational material design for kids", "budget": "$600 - $1,500", "website": "kidsspark.com.au"}
    ]
}

# PDF Generation Function
def create_pdf(name, email, company, content_dict):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", "B", 16)
    pdf.cell(0, 10, f"Proposal Package - {company}", ln=True, align="C")
    pdf.set_font("Arial", "", 10)
    pdf.cell(0, 8, f"Prepared by: {name} | {email}", ln=True, align="C")
    pdf.cell(0, 8, f"Date: {datetime.date.today()}", ln=True, align="C")
    pdf.ln(10)
    
    for section_title, content in content_dict.items():
        pdf.set_font("Arial", "B", 13)
        pdf.cell(0, 10, section_title, ln=True)
        pdf.set_font("Arial", "", 10)
        # Clean text for PDF - remove emojis and handle Unicode
        import re
        emoji_pattern = re.compile(
            "["
            "\U0001F600-\U0001F64F"  # emoticons
            "\U0001F300-\U0001F5FF"  # symbols & pictographs
            "\U0001F680-\U0001F6FF"  # transport & map
            "\U0001F1E0-\U0001F1FF"  # flags (iOS)
            "\U00002700-\U000027BF"  # dingbats
            "\U0001f926-\U0001f937"  # gestures
            "\U00010000-\U0010ffff"  # other unicode
            "\u2640-\u2642"  # gender symbols
            "\u2600-\u2B55"  # misc symbols
            "\u200d"  # zero width joiner
            "\u23cf"  # eject symbol
            "\u23e9"  # fast forward
            "\u231a"  # watch
            "\ufe0f"  # variation selector
            "\u3030"  # wavy dash
            "]+",
            flags=re.UNICODE
        )
        clean_content = emoji_pattern.sub('', content)
        # Ensure UTF-8 compatibility
        clean_content = clean_content.encode('utf-8', 'replace').decode('utf-8')
        pdf.multi_cell(0, 7, clean_content)
        pdf.ln(5)
    
    return pdf.output(dest='S').encode('latin-1')

# Sidebar
st.sidebar.title("ProposalCraft AI")
st.sidebar.markdown("---")

api_key = st.sidebar.text_input("Groq API Key", type="password", help="Enter your Groq API key")
name = st.sidebar.text_input("Your Name", value="Alex Johnson")
email = st.sidebar.text_input("Your Email", value="alex@example.com")
skill = st.sidebar.selectbox("Your Skill", ["AI / Chatbot Development", "Web Development", "Python Automation", "Content Writing", "Graphic Design"])
experience = st.sidebar.selectbox("Experience Level", ["Beginner (0-1 yr)", "Intermediate (1-3 yrs)", "Expert (3+ yrs)"])
tone = st.sidebar.selectbox("Proposal Tone", ["Professional & Formal", "Friendly & Warm", "Bold & Confident"])
mode = st.sidebar.radio("Mode", ["🎲 Auto-Find Client", "📋 Paste Client Info"])

# Main Area
st.title("ProposalCraft AI")
st.markdown("Autonomous AI Proposal Generator for Freelancers")

if mode == "🎲 Auto-Find Client":
    st.subheader("Select a Potential Client")
    available_clients = SAMPLE_CLIENTS.get(skill, [])
    client_options = [f"{c['company']} - {c['industry']} ({c['location']})" for c in available_clients]
    selected_client = st.selectbox("Choose a client:", client_options)
    
    if selected_client:
        client_data = next(c for c in available_clients if f"{c['company']} - {c['industry']} ({c['location']})" == selected_client)
        st.markdown('<div class="client-card">', unsafe_allow_html=True)
        st.markdown(f"**{client_data['company']}**")
        st.markdown(f"<span class='tag'>{client_data['industry']}</span> <span class='tag'>{client_data['location']}</span>", unsafe_allow_html=True)
        st.markdown(f"**Problem:** {client_data['problem']}")
        st.markdown(f"<span class='budget-tag'>Budget: {client_data['budget']}</span>", unsafe_allow_html=True)
        st.markdown(f"**Website:** {client_data['website']}")
        st.markdown('</div>', unsafe_allow_html=True)
        
        company = client_data['company']
        industry = client_data['industry']
        location = client_data['location']
        problem = client_data['problem']
        budget = client_data['budget']
        website = client_data['website']
    else:
        company = industry = location = problem = budget = website = ""
    
    # Store in session state
    st.session_state.company = company
    st.session_state.industry = industry
    st.session_state.location = location
    st.session_state.problem = problem
    st.session_state.budget = budget
    st.session_state.website = website
    # Clear client_info for this mode
    st.session_state.client_info = ''

elif mode == "📋 Paste Client Info":
    st.subheader("Paste Client Information")
    client_info = st.text_area("Paste client LinkedIn profile, job post, or any description...", value=st.session_state.client_info, height=150)
    
    # Simple parsing (in real app, could be more sophisticated)
    company = industry = location = problem = budget = website = ""
    if client_info:
        lines = [line.strip() for line in client_info.split('\n') if line.strip()]
        # First, try keyword-based parsing
        for line in lines:
            if 'company' in line.lower() or 'firm' in line.lower() or 'organization' in line.lower():
                company = line.split(':')[-1].strip() if ':' in line else line.replace('company', '').replace('firm', '').replace('organization', '').strip()
            elif 'industry' in line.lower() or 'sector' in line.lower():
                industry = line.split(':')[-1].strip() if ':' in line else line.replace('industry', '').replace('sector', '').strip()
            elif 'location' in line.lower() or 'city' in line.lower() or 'country' in line.lower():
                location = line.split(':')[-1].strip() if ':' in line else line.replace('location', '').replace('city', '').replace('country', '').strip()
            elif 'problem' in line.lower() or 'need' in line.lower() or 'issue' in line.lower() or 'challenge' in line.lower():
                problem = line.split(':')[-1].strip() if ':' in line else line.replace('problem', '').replace('need', '').replace('issue', '').replace('challenge', '').strip()
            elif 'budget' in line.lower() or 'price' in line.lower():
                budget = line.split(':')[-1].strip() if ':' in line else line.replace('budget', '').replace('price', '').strip()
            elif 'website' in line.lower() or 'site' in line.lower() or 'url' in line.lower():
                website = line.split(':')[-1].strip() if ':' in line else line.replace('website', '').replace('site', '').replace('url', '').strip()
        
        # If company still empty, assume first line is company, second industry, etc.
        if not company and lines:
            company = lines[0]
            if len(lines) > 1:
                industry = lines[1]
            if len(lines) > 2:
                location = lines[2]
            if len(lines) > 3:
                problem = lines[3]
            if len(lines) > 4:
                budget = lines[4]
            if len(lines) > 5:
                website = lines[5]
    
    # Store in session state
    st.session_state.client_info = client_info
    st.session_state.company = company
    st.session_state.industry = industry
    st.session_state.location = location
    st.session_state.problem = problem
    st.session_state.budget = budget
    st.session_state.website = website

# Generate Proposal Button
if st.button("🚀 Generate Proposal", type="primary", use_container_width=True):
    if not api_key:
        st.error("Please enter your Groq API key in sidebar")
    elif mode == "🎲 Auto-Find Client" and not st.session_state.company:
        st.error("Please select a client first")
    elif mode == "📋 Paste Client Info" and not st.session_state.client_info.strip():
        st.error("Please paste client information first")
    else:
        # Agent Thinking Animation
        progress_bar = st.progress(0)
        status_placeholder = st.empty()
        
        steps = [
            "🔎 Identifying client profile...",
            "🧠 Analyzing business needs and pain points...",
            "💡 Crafting solution strategy...",
            "✉️ Writing personalized cold email...",
            "📄 Building professional proposal...",
            "💰 Calculating pricing and timeline...",
            "✅ Proposal ready!"
        ]
        
        for i, step in enumerate(steps):
            status_placeholder.markdown(f'<div class="step-box">{step}</div>', unsafe_allow_html=True)
            progress_bar.progress((i + 1) * 100 // len(steps))
            time.sleep(0.7)
        
        # Groq API Call
        try:
            groq_client = Groq(api_key=api_key)
            prompt = f"""
You are an expert freelance proposal writer. Create a complete professional proposal package.

FREELANCER:
- Name: {name}
- Email: {email}
- Skill: {skill}
- Experience: {experience}
- Tone: {tone}

CLIENT:
- Company: {st.session_state.company}
- Industry: {st.session_state.industry}
- Location: {st.session_state.location}
- Problem: {st.session_state.problem}
- Budget: {st.session_state.budget}
- Website: {st.session_state.website}

Generate exactly 5 sections with exact headers:

## 📧 COLD EMAIL
Subject: [Write compelling subject line]

Write personalized cold email. Max 150 words. Tone: {tone}.
Start with their specific problem. End with clear CTA.
Never use "I hope this email finds you well".

## 🔍 CLIENT ANALYSIS
Write 4-5 sentences deeply analyzing:
- What this client really needs
- Why they have this problem
- What solution would work best
- Why {name} is perfect for this job

## 📄 PROPOSAL

# Proposal for {company}
Prepared by: {name} | {email}

### Understanding Your Challenge
[Explain their problem in detail - show you understand]

### My Proposed Solution
[Detailed solution specific to their problem and industry]

### Deliverables
[Bullet points of exactly what client will receive]

### Timeline
[Week by week breakdown]

### Investment
[Pricing breakdown within their budget range of {budget}]
- Option A (Basic): $X
- Option B (Standard): $X  
- Option C (Premium): $X

### Why Choose Me
[3 specific reasons based on {name}'s skill and experience]

### Next Steps
1. Reply to this proposal
2. Schedule a 30-min discovery call
3. Sign agreement and begin

## 💰 PRICING STRATEGY
Give 3 pricing tips specific to this client and industry.
How to negotiate. What to include. What to avoid.

## 📈 WINNING STRATEGY
Give 5 specific actionable tips to win this exact client.
Be specific to their industry - not generic advice.
"""
            response = groq_client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=3000,
                temperature=0.7
            )
            result = response.choices[0].message.content
            
            # Parse and Display Results
            sections = result.split("##")
            sections = [s.strip() for s in sections if s.strip()]
            
            content_dict = {}
            cold_email = ""
            client_analysis = ""
            proposal = ""
            pricing_strategy = ""
            winning_strategy = ""
            
            for section in sections:
                if "COLD EMAIL" in section:
                    cold_email = section.replace("📧 COLD EMAIL", "").strip()
                    content_dict["Cold Email"] = cold_email
                elif "CLIENT ANALYSIS" in section:
                    client_analysis = section.replace("🔍 CLIENT ANALYSIS", "").strip()
                    content_dict["Client Analysis"] = client_analysis
                elif "PROPOSAL" in section:
                    proposal = section.replace("📄 PROPOSAL", "").strip()
                    content_dict["Proposal"] = proposal
                elif "PRICING STRATEGY" in section:
                    pricing_strategy = section.replace("💰 PRICING STRATEGY", "").strip()
                    content_dict["Pricing Strategy"] = pricing_strategy
                elif "WINNING STRATEGY" in section:
                    winning_strategy = section.replace("📈 WINNING STRATEGY", "").strip()
                    content_dict["Winning Strategy"] = winning_strategy
            
            # Display in Tabs
            tab1, tab2, tab3, tab4, tab5 = st.tabs(["📧 Cold Email", "🔍 Client Analysis", "📄 Full Proposal", "💰 Pricing Strategy", "📈 Winning Strategy"])
            
            with tab1:
                st.markdown(cold_email)
                st.download_button(
                    label="📥 Download as TXT",
                    data=cold_email,
                    file_name=f"cold_email_{st.session_state.company}.txt",
                    mime="text/plain"
                )
            
            with tab2:
                st.markdown(client_analysis)
                st.download_button(
                    label="📥 Download as TXT",
                    data=client_analysis,
                    file_name=f"client_analysis_{st.session_state.company}.txt",
                    mime="text/plain"
                )
            
            with tab3:
                st.markdown(proposal)
                st.download_button(
                    label="📥 Download as TXT",
                    data=proposal,
                    file_name=f"proposal_{st.session_state.company}.txt",
                    mime="text/plain"
                )
            
            with tab4:
                st.markdown(pricing_strategy)
                st.download_button(
                    label="📥 Download as TXT",
                    data=pricing_strategy,
                    file_name=f"pricing_strategy_{st.session_state.company}.txt",
                    mime="text/plain"
                )
            
            with tab5:
                st.markdown(winning_strategy)
                st.download_button(
                    label="📥 Download as TXT",
                    data=winning_strategy,
                    file_name=f"winning_strategy_{st.session_state.company}.txt",
                    mime="text/plain"
                )
            
            # PDF Download Button
            pdf_bytes = create_pdf(name, email, st.session_state.company, content_dict)
            st.download_button(
                label="📥 Download Full Package as PDF",
                data=pdf_bytes,
                file_name=f"proposal_package_{st.session_state.company}.pdf",
                mime="application/pdf",
                type="primary"
            )
            
            # Metrics Row
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("Client", st.session_state.company)
            with col2:
                st.metric("Budget Range", st.session_state.budget)
            with col3:
                st.metric("Sections Generated", "5")
            with col4:
                st.metric("Ready to Send", "✅ Yes")
                
        except Exception as e:
            st.error(f"Error: {str(e)}")
            st.exception(e)

# Footer
st.markdown("---")
st.markdown("Built with Streamlit + Groq AI · ProposalCraft AI v1.0")