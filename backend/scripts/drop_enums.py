"""
Script to drop all enum types in the database
"""
import asyncio
from sqlalchemy import text
from src.core.database import SessionLocal

async def drop_all_enums():
    async with SessionLocal() as session:
        # Get all enum types
        result = await session.execute(
            text("""
                SELECT t.typname, t.oid 
                FROM pg_type t 
                JOIN pg_catalog.pg_namespace n ON n.oid = t.typnamespace 
                WHERE t.typtype = 'e' 
                AND n.nspname = 'public';
            """)
        )
        
        enum_types = result.fetchall()
        
        print(f"Found {len(enum_types)} enum types")
        
        # Drop each enum type
        for enum_type in enum_types:
            enum_name = enum_type[0]
            try:
                print(f"Dropping enum type: {enum_name}")
                await session.execute(text(f'DROP TYPE IF EXISTS "{enum_name}" CASCADE;'))
                await session.commit()
                print(f"Successfully dropped {enum_name}")
            except Exception as e:
                print(f"Error dropping {enum_name}: {str(e)}")
                await session.rollback()
        
        print("Finished dropping enum types")

if __name__ == "__main__":
    asyncio.run(drop_all_enums())