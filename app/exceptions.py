class CustomExceptionA(Exception):
    status_code = 409
    error_type = "CustomAError"


class CustomExceptionB(Exception):
    status_code = 404
    error_type = "CustomBError"
