1. Customer (KYC)
 --> Signup
 --> email & Password (email validated)

 ## Details 
 - Full legal name
 - Nationality
 - Residence
 - DOB (mm/dd/yyyy)
 - ID no./ Passport  (IPRS)
 - KRA Pin. A0000001234K (iTax API)

## Details 2 (later updates)
 - Upload ID front & Back
 - Tax Document (PDF) 

3 business days approval
assigned Customer ID after approval to send to institutions to request

**Customer Upload Details**
1. Bank statement --> cashflow
2. Lending History --> other lending institutions
3. Investment Portfolio --> Savings & Investments
4. Mobile Money Statement --> Business Till/Paybill

**Approve & Confirm Requests**
 - Details (not including credit status)
 - Request to view info

2. Subscribers (KYB)
 --> Signup
 --> Company email & Password

 ## Details
 - Legal Names
 - Brand Name
 - Registration Number
 - Date of Incorporation
 - Legal Entity type (LTD/ SACCO/ Micro-Finance)
 - Physical Address

## Details 2
 - Financial License no.
 - License regulatory body (CBK)
 - KRA Pin no.
 - ODPC

## Details Upload
 - KRA Pin
 - License CBK
 - Certificate of Incorporation 
 - CR12
 - ODPC cert

3 Business days for approval
  assigned Subscriber ID
**Roles for Subscribers**
1. General Manager
  - signup
  - view lendings history (loans given)
  - overview (Who asked for detail request of customer)
  - approve or deny requests

2. Lending Officers
   - Request for Customer details --> Approval from Customer (Lending institutions are annonymous)
      --> Personal details (Name, Acc ID)
      --> Credit Score (determined by cashflow/status/amount/investments)
      --> Amount loaned
      --> Status (late/default/ontime/fully paid)
   - Request other information (Why)
      --> Cashflow General Info
      --> investments (Types only and amounts not specifics [Index Fund,equties,shares, fixed savings, mmf etc] no institutions)
      --> pledged as collateral (enter details to see if already claimed)

   - Upload loan approval 
      --> Approval from GM
   - Upload payment status (late/ defaulted/fully paid) 
      --> Approval from GM

3. Financial Auditor
   - Loan History of the company 
   - Payment status 

4. IT Admin 
   - Admin (assign roles, suspend, delete)
   - Initate recovery code if forgot password
   - Change details (Username & Role)
   - Create new account (Username, Name, Initial Password) 
        --> Role logsin - creates new password - logs back in - setup MFA(Optional)

3. Bureau
 
 - Review Account Details (Approve/ Reject)
 - Delete/ Suspends accounts  --> Customer & Subscribers
 - Creates Subscrption plans --
 - Resolve Conflics (If customer sents a complaint bureau haults the status to not affect the score)

 **Roles for Bureau**
 1. GM 
    - overview
    - approve/ deny requests

 2. IT admin
     - Assigns internal accounts & roles
     - creates new account username, name, initial password
     - disables account for internal team

 3. Customer support 
     - Suspends temporarily Details given by the subscriber (Dispute under review status)
     - Resolve Customer and subscriber account
        --> Main account lost (give username only no password)
        --> Recovery passcode (forgotten password and cannot manually request it through email)
        --> Change details (approval from GM[if details change]/ Customer) Legal details cannot be changed by customer

     


## Dev Roles
1. Authentication, security, reports (Victor)
    --> RBAC
    --> validation
    --> decorators
    --> signup
    -->login
2. Customer, documents, Upload  (Godwill)
    -->Details
    -->page
3. Lending Officer (Get,post, push, patch) (Faith)
    --page
4. GM (Get,post, push, path) (Brian )
    --> page
5. IT admin (Get,post, push, path, delete) (Godwill)
    --> page
5. Financial Auditor (Read Access only get) (Faith)
    --> page 
6. Customer Support ( victor)