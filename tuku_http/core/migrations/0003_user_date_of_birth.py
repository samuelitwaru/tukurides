from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('core', '0002_rider_otp_code_rider_otp_expires_at'),
    ]

    operations = [
        migrations.AddField(
            model_name='user',
            name='date_of_birth',
            field=models.DateField(blank=True, null=True),
        ),
    ]
