import copy
from rest_framework import permissions

class IsAdminOrReadOnly(permissions.BasePermission):
    
    def has_permission(self, request, view):

        #safe methods: head,options,get

        if  request.method in permissions.SAFE_METHODS:
            return True
        return bool(request.user and request.user.is_staff)

class SendPrivateEmailToCustomerPermission(permissions.BasePermission):
    
    def has_permission(self, request, view):

        #has_perm check if the user has a permission or not
        if request.user and request.user.has_perm('store.send_private_email'):
            return True




class CustomDjangoModelPermissions(permissions.DjangoModelPermissions):

    def __init__(self):

        #we make a copy to ensure that perms_map doesnt affect the perms_map in the permissions.DjangoModelPermissions
        self.perms_map=copy.deepcopy(self.perms_map)

        self.perms_map['GET'] = ['%(app_label)s.view_%(model_name)s']

        