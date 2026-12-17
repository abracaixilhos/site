<?php
/**
 * Configuração do formulário. Este ficheiro está bloqueado ao acesso direto
 * pelo .htaccess. ALTERE os valores marcados antes de publicar.
 */
if (!defined('PHP_VERSION') || basename($_SERVER['SCRIPT_FILENAME'] ?? '') === 'config.php') {
    http_response_code(404);
    exit;
}

return [
    // Para onde chegam os pedidos de orçamento  (ALTERAR)
    'mail_to'      => 'geral@abracaixilhos.com',
    // Remetente — deve ser um endereço do próprio domínio (SPF/DKIM)  (ALTERAR)
    'mail_from'    => 'site@abracaixilhos.com',
    // Mostrado ao cliente se o envio falhar
    'phone'        => '219 940 295',
    // Pasta privada para o limite de envios (fora da raiz pública, se possível)
    'storage_dir'  => __DIR__ . '/_storage',
    // Texto aleatório e secreto (ALTERAR — ex.: 40+ caracteres aleatórios)
    'secret_salt'  => 'kzCXaQxdO3FjYumsZjHCpReG4GvUPd1LGL-RDXVevljsam4Io6c3aw',
    // Anti-spam
    'max_per_hour' => 5,
    'min_seconds'  => 4,
];
