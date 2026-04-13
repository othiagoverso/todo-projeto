import psycopg2
import os
import time

def conectar():
    # Tenta conectar algumas vezes (o banco demora um pouco pra iniciar)
    for tentativa in range(10):
        try:
            conn = psycopg2.connect(
                host=os.getenv("DB_HOST", "localhost"),
                user=os.getenv("DB_USER", "usuario"),
                password=os.getenv("DB_PASSWORD", "senha123"),
                dbname=os.getenv("DB_NAME", "tarefas")
            )
            return conn
        except Exception:
            print(f"Aguardando banco de dados... ({tentativa + 1}/10)")
            time.sleep(2)
    raise Exception("Não foi possível conectar ao banco!")

def criar_tabela(conn):
    with conn.cursor() as cur:
        cur.execute("""
            CREATE TABLE IF NOT EXISTS tarefas (
                id SERIAL PRIMARY KEY,
                titulo TEXT NOT NULL,
                feita BOOLEAN DEFAULT FALSE
            )
        """)
    conn.commit()

def adicionar_tarefa(conn, titulo):
    with conn.cursor() as cur:
        cur.execute("INSERT INTO tarefas (titulo) VALUES (%s)", (titulo,))
    conn.commit()
    print(f"✅ Tarefa '{titulo}' adicionada!")

def listar_tarefas(conn):
    with conn.cursor() as cur:
        cur.execute("SELECT id, titulo, feita FROM tarefas ORDER BY id")
        tarefas = cur.fetchall()

    if not tarefas:
        print("Nenhuma tarefa cadastrada.")
        return

    print("\n--- Suas tarefas ---")
    for id, titulo, feita in tarefas:
        status = "✔" if feita else "○"
        print(f"[{id}] {status} {titulo}")
    print()

def completar_tarefa(conn, id):
    with conn.cursor() as cur:
        cur.execute("UPDATE tarefas SET feita = TRUE WHERE id = %s", (id,))
    conn.commit()
    print(f"Tarefa {id} marcada como concluída!")

def deletar_tarefa(conn, id):
    with conn.cursor() as cur:
        cur.execute("DELETE FROM tarefas WHERE id = %s", (id,))
    conn.commit()
    print(f"Tarefa {id} deletada.")

def menu():
    conn = conectar()
    criar_tabela(conn)
    print("=== Lista de Tarefas ===")

    while True:
        print("\n1. Adicionar tarefa")
        print("2. Listar tarefas")
        print("3. Completar tarefa")
        print("4. Deletar tarefa")
        print("5. Sair")

        opcao = input("\nEscolha: ").strip()

        if opcao == "1":
            titulo = input("Nome da tarefa: ").strip()
            adicionar_tarefa(conn, titulo)
        elif opcao == "2":
            listar_tarefas(conn)
        elif opcao == "3":
            id = int(input("ID da tarefa: "))
            completar_tarefa(conn, id)
        elif opcao == "4":
            id = int(input("ID da tarefa: "))
            deletar_tarefa(conn, id)
        elif opcao == "5":
            print("Até mais!")
            break
        else:
            print("Opção inválida.")

    conn.close()

if __name__ == "__main__":
    menu()