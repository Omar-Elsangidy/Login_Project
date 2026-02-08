from django import template
register = template.Library()

def getattr(obj, attr):
    return getattr(obj, attr, None)