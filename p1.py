import requests
import json
import mysql.connector


def remover_hifen(texto):
    if isinstance(texto, str):

        return texto.replace('-', '')
    else:
        print("Atenção: A entrada não é uma string.")
        return str(texto)


cep = input("Informe o CEP: ")
while len(cep) != 8:
    print("O CEP deve ter 8 números, digite um CEP válido: ")
    cep = input("Informe o CEP: ")


url = f"https://viacep.com.br/ws/{cep}/json/"

try:
    response = requests.get(url)

    response.raise_for_status()

    dados = response.json()

    print(f"{dados['cep']}: {dados['logradouro']}, {dados['bairro']}, {dados['localidade']} - {dados['uf']}, Região: {dados['regiao']}, ddd: {dados['ddd']}")

    try:
        # Estabeleça a conexão com o banco de dados
        conexao = mysql.connector.connect(
            host="localhost",  # ou o endereço do seu servidor
            user="root",
            password="R00t!@##@!",
            database="enderecos"
        )
        if conexao.is_connected():
            print("Conexão com o MySQL estabelecida com sucesso!")

        cursor = conexao.cursor()
        sql_select = "SELECT * from endereco"
        sql_insert = "INSERT INTO endereco (cep, bairro, logradouro, localidade, uf) VALUES (%s, %s, %s, %s, %s)"
        valores = (remover_hifen(dados['cep']), dados['bairro'],
                   dados['logradouro'], dados['localidade'], dados['uf'])
        cursor.execute(sql_insert, valores)
        conexao.commit()

        print(f"\nDados inseridos com sucesso!")
        print(f"Número de linhas afetadas: {cursor.rowcount}")
    except mysql.connector.Error as err:
        print(f"Erro ao conectar ao MySQL: {err}")

    finally:
        # Feche o cursor e a conexão (é uma boa prática fazer isso)
        if 'cursor' in locals() and cursor is not None:
            cursor.close()
        if 'conexao' in locals() and conexao.is_connected():
            conexao.close()
            print("Conexão com o MySQL fechada.")


except requests.exceptions.RequestException as e:
    print(f"Erro ao fazer a requisição: {e}")
except json.JSONDecodeError:
    print("Erro ao decodificar o JSON.")
except KeyError as e:
    print(f"Chave ausente no JSON: {e}")
