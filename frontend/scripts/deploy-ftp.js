const FTP = require('basic-ftp');
const path = require('path');
require('dotenv').config();

async function deployToFTP() {
  const client = new FTP.Client();
  client.ftp.verbose = true;
  
  try {
    console.log('Conectando ao servidor FTP...');
    await client.access({
      host: process.env.FTP_HOST,
      user: process.env.FTP_USER,
      password: process.env.FTP_PASSWORD,
      secure: false
    });

    console.log('Navegando para diretório remoto...');
    await client.ensureDir(process.env.FTP_REMOTE_PATH || '/public_html/');

    console.log('Removendo arquivos antigos...');
    try {
      await client.clearWorkingDir();
    } catch (error) {
      console.log('Não foi possível limpar diretório (talvez esteja vazio)');
    }

    console.log('Fazendo upload dos arquivos...');
    await client.uploadFromDir(path.join(__dirname, '../build'));

    console.log('Deploy concluído com sucesso!');
    console.log(`Site disponível em: https://${process.env.FTP_HOST}`);
  } catch (error) {
    console.error('Erro no deploy:', error);
    process.exit(1);
  } finally {
    client.close();
  }
}

deployToFTP();