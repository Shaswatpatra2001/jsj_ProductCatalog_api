# jsj_product_catalog/schema.py

from drf_yasg.generators import OpenAPISchemaGenerator
from drf_yasg.inspectors import SwaggerAutoSchema

class CustomAutoSchema(SwaggerAutoSchema):
    def get_operation(self, operation_keys=None):
        operation = super().get_operation(operation_keys)
        
        # Remove duplicate parameters
        if 'parameters' in operation:
            seen = set()
            unique_params = []
            for param in operation['parameters']:
                param_id = (param['name'], param['in'])
                if param_id not in seen:
                    seen.add(param_id)
                    unique_params.append(param)
            operation['parameters'] = unique_params
        
        return operation

class CustomSchemaGenerator(OpenAPISchemaGenerator):
    def get_schema(self, request=None, public=False):
        schema = super().get_schema(request, public)
        
        # Clean up paths to remove duplicates
        for path, path_obj in schema.paths.items():
            for method, operation in path_obj.items():
                if hasattr(operation, 'parameters') and operation.parameters:
                    seen = set()
                    unique_params = []
                    for param in operation.parameters:
                        param_id = (param.name, param.in_)
                        if param_id not in seen:
                            seen.add(param_id)
                            unique_params.append(param)
                    operation.parameters = unique_params
        
        return schema