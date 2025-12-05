from django.contrib import admin
from collects.models import Collect, Payment


class PaymentInline(admin.TabularInline):
    model = Payment
    extra = 0
    readonly_fields = ['donor', 'amount', 'created_at']
    can_delete = False


@admin.register(Collect)
class CollectAdmin(admin.ModelAdmin):
    list_display = ['title', 'author', 'occasion', 'target_amount', 'collected_amount', 'end_date', 'created_at']
    list_filter = ['occasion', 'created_at']
    search_fields = ['title', 'description', 'author__username']
    readonly_fields = ['created_at', 'collected_amount', 'contributors_count']
    inlines = [PaymentInline]

    def collected_amount(self, obj):
        return f'{obj.collected_amount} руб.'

    collected_amount.short_description = 'Собрано'

    def contributors_count(self, obj):
        return obj.contributors_count

    contributors_count.short_description = 'Участников'


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ['collect', 'donor', 'amount', 'created_at']
    list_filter = ['created_at']
    search_fields = ['collect__title', 'donor__username']
    readonly_fields = ['created_at']
