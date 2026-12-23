# this  makes  vpc.id which is aws_vpc.app1.id
resource "aws_vpc" "mine" {
  cidr_block = "10.167.0.0/16"

  tags = {
    Name    = "mine"
    Service = "application1"
    Owner   = "Chewbacca"
    Planet  = "Mustafar"
  }
}
