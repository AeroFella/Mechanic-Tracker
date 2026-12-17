To run locally:

cd backend
python -m venv venv
pip install -r requirements.txt
uvicorn main:app --reload

Open a new terminal, license key can be got on PrimeUI componenet library online or else deal with the watermark
Create `frontend/.env.local` containing `VITE_PRIMEUI_LICENSE=<your key>`
cd frontend
npm install
npm run dev
 
open url in browser

--------------
To deploy with github actions and aws
Add the aws credentials to github actions secrets
Add another secret for the PrimeUI license

PRIMEUI_LICENSE
as the name of the secret and then get the license key from the PrimeUI componenet library or else deal with the watermark.