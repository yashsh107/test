
from django.db import connections
from django.conf import settings
import logging
from typing import Dict, List, Optional
from decimal import Decimal
from typing import Dict, List, Optional
import logging
from django.http import JsonResponse


logger = logging.getLogger(__name__)

class CMAService:
    """Service for handling CMA RDS database operations using raw queries"""
    
    def __init__(self):
        self.connection_name = 'aws_rds'
    
    def get_connection(self):
        """Get AWS RDS database connection"""
        try:
            return connections[self.connection_name]
        except Exception as e:
            logger.error(f"Failed to get AWS RDS connection: {e}")
            raise
    
    def execute_select_query(self, query: str, params: list = None) -> List[Dict]:
        """Execute a SELECT query and return results as list of dictionaries"""
        try:
            with self.get_connection().cursor() as cursor:
                logger.info(f"Executing query: {query} with params: {params}")
                cursor.execute(query, params or [])
                
                # Get column names
                columns = [col[0] for col in cursor.description]
                
                # Convert rows to dictionaries
                results = []
                for row in cursor.fetchall():
                    row_dict = dict(zip(columns, row))
                    # Convert Decimal to float for JSON serialization
                    for key, value in row_dict.items():
                        if isinstance(value, Decimal):
                            row_dict[key] = float(value)
                    results.append(row_dict)
                
                logger.info(f"Query returned {len(results)} rows")
                return results
                
        except Exception as e:
            logger.error(f"Query execution error: {e}")
            logger.error(f"Query: {query}")
            logger.error(f"Params: {params}")
            raise
    
    def execute_single_query(self, query: str, params: list = None) -> Optional[Dict]:
        """Execute a SELECT query and return single result as dictionary"""
        results = self.execute_select_query(query, params)
        return results[0] if results else None
    
    def execute_update_query(self, query: str, params: list = None) -> int:
        """Execute UPDATE/INSERT/DELETE query and return affected rows count"""
        try:
            with self.get_connection().cursor() as cursor:
                logger.info(f"Executing update: {query} with params: {params}")
                cursor.execute(query, params or [])
                affected_rows = cursor.rowcount
                logger.info(f"Update affected {affected_rows} rows")
                return affected_rows
                
        except Exception as e:
            logger.error(f"Update execution error: {e}")
            logger.error(f"Query: {query}")
            logger.error(f"Params: {params}")
            raise
    
    def test_connection(self) -> bool:
        """Test the AWS RDS connection"""
        try:
            with self.get_connection().cursor() as cursor:
                cursor.execute("SELECT 1")
                return True
        except Exception as e:
            logger.error(f"Connection test failed: {e}")
            return False
        


class ContractService(CMAService):
    """Service for contract-related CMA RDS database operations"""
    
    def get_association_data_by_code(self, association_code) :
        """
        Get association contract data from cma.contracts table using association_code
        """
        query = f"""
            SELECT 
                association_code,
                association_name,
                market,
                service_type,
                monthly_management_fee,
                visit_frequency,
                number_of_property_visits,
                number_of_virtual_meetings_per_year,
                number_of_in_person_meetings_per_year,
                additional_virtual_annual_meeting,
                additional_in_person_annual_meeting,
                county
            FROM cma.contracts 
            WHERE association_code = {association_code}
            ORDER BY created_ts DESC
            LIMIT 1
        """
        
        try:
            result = self.execute_single_query(query)
            if result:
                logger.info(f"Found association data for code: {association_code}")
                return result
            else:
                logger.warning(f"No association found for code: {association_code}")
                return None
                
        except Exception as e:
            logger.error(f"Error fetching association data for {association_code}: {e}")
            raise

    
    def get_current_drives(self, association_code) :
        """
        Get current drives detail of associations
        """
        query = f"""
            SELECT 
                visit_frequency,
                number_of_property_visits
            FROM cma.contracts 
            WHERE association_code = {association_code}
            ORDER BY created_ts DESC
            LIMIT 1
        """
        
        try:
            result = self.execute_single_query(query)
            if result:
                logger.info(f"Found association current drives: {association_code}")
                return result
            else:
                logger.warning(f"No association current drives: {association_code}")
                return None
                
        except Exception as e:
            logger.error(f"Error fetching association current drive data for {association_code}: {e}")
            raise        



def test_contracts_table_connection():
    """
    Test endpoint to verify connection to contracts table
    GET /api/test-contracts-connection/
    """
    try:
        aws_service = ContractService()
        
        # Test basic connection
        if not aws_service.test_connection():
            return JsonResponse({
                'success': False,
                'error': 'Failed to connect to AWS RDS'
            }, status=500)
        
        # Test contracts table access by getting count
        query = """
            SELECT 
                association_code,
                association_name,
                service_type,
                monthly_management_fee,
                visit_frequency,
                number_of_property_visits,
                number_of_virtual_meetings_per_year,
                number_of_in_person_meetings_per_year,
                additional_virtual_annual_meeting,
                additional_in_person_annual_meeting,
                county
            FROM cma.contracts 
            WHERE association_code = 1226
            ORDER BY created_ts DESC
            LIMIT 1
        """
        result = aws_service.execute_single_query(query)
        print(result)
        
        return JsonResponse({
            'success': True,
            'message': 'Connection to contracts table successful',
            'total_contracts': result['association_code'] if result else 0
        })
        
    except Exception as e:
        logger.error(f"Connection test error: {e}")
        return JsonResponse({
            'success': False,
            'error': f'Connection test failed: {str(e)}'
        }, status=500)