import React from 'react';
import { 
  Container, 
  Typography, 
  Button, 
  Card, 
  CardHeader, 
  CardContent, 
  CardFooter,
  Grid,
  Input
} from './index';

export function DesignSystemDemo() {
  return (
    <Container size="large" padding="large">
      <Typography variant="display" center>
        Design System Demo
      </Typography>
      
      <Typography variant="body" color="muted" center>
        Demonstração dos componentes do sistema de design
      </Typography>

      <Grid columns={3} gap="lg">
        <Card variant="default">
          <CardHeader
            title="Tipografia"
            subtitle="Diferentes variações de texto"
          />
          <CardContent>
            <Typography variant="h3">Título H3</Typography>
            <Typography variant="body">
              Texto corpo padrão para leitura geral.
            </Typography>
            <Typography variant="caption" color="muted">
              Texto pequeno e discreto
            </Typography>
          </CardContent>
        </Card>

        <Card variant="default">
          <CardHeader
            title="Botões"
            subtitle="Diferentes estilos e tamanhos"
          />
          <CardContent>
            <Grid columns={1} gap="sm">
              <Button variant="primary">Botão Primário</Button>
              <Button variant="secondary">Botão Secundário</Button>
              <Button variant="outline">Botão Outline</Button>
            </Grid>
          </CardContent>
        </Card>

        <Card variant="default">
          <CardHeader
            title="Formulários"
            subtitle="Campos de entrada de dados"
          />
          <CardContent>
            <Grid columns={1} gap="sm">
              <Input 
                type="text"
                placeholder="Nome completo"
                label="Nome"
              />
              <Input 
                type="email"
                placeholder="seu@email.com"
                label="E-mail"
              />
              <Input 
                type="tel"
                placeholder="(11) 99999-9999"
                label="Telefone"
              />
            </Grid>
          </CardContent>
          <CardFooter>
            <Button variant="primary" fullWidth>
              Enviar Formulário
            </Button>
          </CardFooter>
        </Card>
      </Grid>
    </Container>
  );
}