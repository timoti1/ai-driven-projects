#include "dnd_character.h"
#include <cstdlib>
namespace dnd_character {
static int roll(){ int sum=0; for(int k=0;k<4;k++){ int d=1+rand()%6; if(k==0||d<sum) {} sum+=d; } return sum; }
Character::Character(){ auto r=[](){ int vals[4]; for(int k=0;k<4;k++) vals[k]=1+rand()%6; int min=6; for(int v:vals) if(v<min) min=v; int sum=0; for(int v:vals) sum+=v; return sum-min; }; s_=r(); d_=r(); c_=r(); i_=r(); ch_=r(); w_=r(); }
int Character::get_strength() const { return s_; } int Character::get_dexterity() const { return d_; } int Character::get_constitution() const { return c_; } int Character::get_intelligence() const { return i_; } int Character::get_charisma() const { return ch_; } int Character::get_wisdom() const { return w_; }
int Character::get_modifier(int score){ return (score-10)/2; }
}