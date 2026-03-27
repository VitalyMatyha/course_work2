"""
Планировщик автоматической отправки рассылок (django-apscheduler).
Раскомментировать в config/settings.py: 'django_apscheduler'
И выполнить: pip install django-apscheduler
"""
# from apscheduler.schedulers.background import BackgroundScheduler
# from django_apscheduler.jobstores import DjangoJobStore
#
# def send_scheduled_mailings():
#     from django.core.management import call_command
#     call_command('send_mailings')
#
# def start_scheduler():
#     scheduler = BackgroundScheduler()
#     scheduler.add_jobstore(DjangoJobStore(), "default")
#     scheduler.add_job(send_scheduled_mailings, 'interval', minutes=1, id='send_mailings')
#     scheduler.start()
