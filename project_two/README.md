# Jetab Carwash

Jetab Carwash is a Django staff dashboard for recording completed wash services,
maintaining service prices, and tracking paid income.

## Run locally (Windows PowerShell)

From the `project_two` directory:

```powershell
.\venv\Scripts\python.exe -m pip install -r requirements.txt
.\venv\Scripts\python.exe manage.py migrate
.\venv\Scripts\python.exe manage.py createsuperuser
.\venv\Scripts\python.exe manage.py runserver
```

Open <http://127.0.0.1:8000/> and sign in with the staff account you created.
The admin site is at <http://127.0.0.1:8000/admin/>.

## First-time setup

The database is seeded with Car wash, Rug washing, Tricycle wash,
Motorcycle wash, and Bus wash. Prices are intentionally blank and the services
start inactive. In **Services & prices** in the admin site, enter your actual
local-currency prices and activate the services you offer. The dashboard will
then allow wash records to be entered.

Each wash record stores the service price at the time of the wash, so later
price changes do not alter past records. The dashboard lists completed washes,
supports searching and payment filtering, and shows all-time, daily, and
monthly income. Income totals include paid records only; unpaid records remain
visible and are counted separately.

The project uses UTC by default. Change `TIME_ZONE` in `config/settings.py` to
your local timezone if daily and monthly dashboard boundaries should use it.
