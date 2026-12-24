from django.db import migrations, models

def mark_legacy_transfers(apps, schema_editor):
    Expense = apps.get_model("expense_app", "ExpensesList")
    Expense.objects.filter(description__startswith="Transferred to").update(is_transfer=True)
    Expense.objects.filter(description__startswith="Received from").update(is_transfer=True)

class Migration(migrations.Migration):
    dependencies = [("expense_app", "0019_biketrip")]
    operations = [
        migrations.AddField(model_name="expenseslist", name="is_transfer", field=models.BooleanField(db_index=True, default=False)),
        migrations.AddField(model_name="expenseslist", name="transfer_reference", field=models.UUIDField(blank=True, db_index=True, null=True)),
        migrations.RunPython(mark_legacy_transfers, migrations.RunPython.noop),
    ]
